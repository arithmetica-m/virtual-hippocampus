"""
Step 6a -- the reader: turning sentences back into memories.

A small language model, trained here, that reads each sentence and produces the
structured observation the memory engine needs. It is five simple models sharing one
text representation (character and word patterns, TF-IDF):

    kind      fact about a topic / one-off event / taking something back
    slot      which topic ("comp sci" -> study_goal)
    value     which value, per topic ("comp sci" -> computer science)
    remember  is this a "please remember this" request?
    emotion   how emotional does it sound? (a number, 0-1)

Two versions:
    Reader(embed=False)  spelling patterns only -- learns exact wordings
    Reader(embed=True)   adds a pretrained sentence model (all-MiniLM-L6-v2) that already
                         knows meaning ("don't forget" ~ "remember"), plus a comparison of
                         each sentence with every value's name, so unseen synonyms
                         ("CS" -> computer science) can still be recognised.

Trained on the 30 training lives, graded on the 100 test lives (sentences -- and, with
the split phrasebooks, whole phrasings and synonyms -- it has never seen). Mistakes are deliberately passed on to the memory systems, so step 6b can
measure how each memory design copes with an imperfect reader -- the real situation.

Simplification (documented in the README): for one-off events the reader finds out
*that* something happened, how it felt and whether it should be remembered; the event
keeps its diary reference and canonical description, so exam questions about events can
still be marked exactly.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Sequence

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, Ridge

from .language import speak
from .memory import SeenObservation
from .world import SLOTS, Life, Observation


def _kind(o: Observation) -> str:
    if o.kind == "retraction":
        return "retraction"
    return "episode" if o.category == "episode" else "topic"


_ENCODER = None


def encoder():
    """The pretrained sentence model, loaded once (runs offline after the first download).

    The model is public, so it is fetched with token=False. Without that, an expired Hugging
    Face login in the user's environment makes the hub try to refresh it, and the failed refresh
    breaks the request even when the model is already complete in the local cache.
    """
    global _ENCODER
    if _ENCODER is None:
        from sentence_transformers import SentenceTransformer
        name = "sentence-transformers/all-MiniLM-L6-v2"
        try:
            _ENCODER = SentenceTransformer(name, token=False)
        except TypeError:          # older sentence-transformers took use_auth_token
            _ENCODER = SentenceTransformer(name, use_auth_token=False)
    return _ENCODER


_MEMO: Dict[str, np.ndarray] = {}


def embed(texts):
    """Meaning vectors, cached by text (the same sentence is never encoded twice)."""
    texts = list(texts)
    missing = list({t for t in texts if t not in _MEMO})
    if missing:
        vecs = encoder().encode(missing, batch_size=256, normalize_embeddings=True,
                                show_progress_bar=False)
        _MEMO.update(zip(missing, vecs))
    return np.array([_MEMO[t] for t in texts])


class Reader:
    def __init__(self, C: float = 10.0, embed: bool = False, embed_weight: float = 1.0):
        self.C = C
        self.use_embed = embed
        self.embed_weight = embed_weight
        self.name = "reader+meaning" if embed else "reader"

    # ------------------------------------------------------------------ training
    def _features(self, texts, fit=False):
        if fit:
            self.char = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2,
                                        sublinear_tf=True, lowercase=True)
            self.word = TfidfVectorizer(analyzer="word", ngram_range=(1, 2), min_df=1,
                                        sublinear_tf=True, lowercase=True)
            parts = [self.char.fit_transform(texts), self.word.fit_transform(texts)]
        else:
            parts = [self.char.transform(texts), self.word.transform(texts)]
        if not self.use_embed:
            return hstack(parts).tocsr(), None
        E = embed(texts)
        return hstack(parts + [csr_matrix(self.embed_weight * E)]).tocsr(), E

    def _value_features(self, X, E, slot, rows):
        """For value models: text features plus similarity to every value's name, so a
        synonym never seen in training can still land near the right value."""
        if E is None:
            return X[rows]
        names = self._value_names[slot]
        sims = E[rows] @ self._value_vecs[slot].T                  # (rows, n_values)
        return hstack([X[rows], csr_matrix(3.0 * sims)]).tocsr()

    def fit(self, lives: Sequence[Life]) -> "Reader":
        texts, obs = [], []
        for life in lives:
            texts += speak(life)
            obs += life.observations
        X, E = self._features(texts, fit=True)
        if self.use_embed:
            self._value_names = {s.name: list(s.values) for s in SLOTS.values()}
            self._value_vecs = {n: embed(v) for n, v in self._value_names.items()}
        kinds = np.array([_kind(o) for o in obs])
        # intent (what kind of sentence; is it a request?) is judged from MEANING only when
        # meaning vectors are available: intent generalises across wordings, spelling doesn't
        Xi = E if E is not None else X
        self.kind_model = LogisticRegression(C=self.C, max_iter=3000,
                                             class_weight="balanced").fit(Xi, kinds)

        sl = np.flatnonzero(kinds != "episode")                 # topic statements + retractions
        self.slot_model = LogisticRegression(C=self.C, max_iter=3000).fit(
            X[sl], [obs[i].slot for i in sl])

        self.value_models: Dict[str, LogisticRegression] = {}
        for slot in SLOTS:
            idx = [i for i in np.flatnonzero(kinds == "topic") if obs[i].slot == slot]
            labels = [obs[i].value for i in idx]
            if len(set(labels)) >= 2:
                self.value_models[slot] = LogisticRegression(C=self.C, max_iter=3000).fit(
                    self._value_features(X, E, slot, idx), labels)
            elif labels:
                self.value_models[slot] = labels[0]              # only one value ever seen

        self.remember_model = LogisticRegression(C=self.C, max_iter=3000, class_weight="balanced").fit(
            Xi, [o.remember_request for o in obs])
        self.emotion_model = Ridge(alpha=1.0).fit(X, [o.emotion for o in obs])
        return self

    # ------------------------------------------------------------------ reading
    def read_all(self, life: Life) -> List[SeenObservation]:
        """Read a whole life's sentences, in order, as a listener would."""
        texts = speak(life)
        X, E = self._features(texts)
        Xi = E if E is not None else X
        kinds = self.kind_model.predict(Xi)
        slots = self.slot_model.predict(X)
        remember = self.remember_model.predict(Xi)
        emotion = np.clip(self.emotion_model.predict(X), 0.0, 1.0)
        out: List[SeenObservation] = []
        last_said: Dict[str, int] = {}          # slot -> id of the latest statement read about it
        for i, (o, text) in enumerate(zip(life.observations, texts)):
            k = kinds[i]
            if k == "episode" or (k != "topic" and o.category == "episode"):
                # event: diary reference and description kept (see module docstring)
                seen = SeenObservation(o.id, o.day, o.slot if o.category == "episode" else f"episode:x{o.id}",
                                       o.value, "episode", text, float(emotion[i]),
                                       bool(remember[i]), None)
            elif k == "retraction":
                slot = str(slots[i])
                seen = SeenObservation(o.id, o.day, slot, None, SLOTS[slot].category, text,
                                       float(emotion[i]), False, last_said.get(slot))
            else:
                slot = str(slots[i])
                vm = self.value_models.get(slot)
                if vm is None:
                    value = None
                elif isinstance(vm, str):
                    value = vm
                else:
                    value = str(vm.predict(self._value_features(X, E, slot, [i]))[0])
                seen = SeenObservation(o.id, o.day, slot, value, SLOTS[slot].category, text,
                                       float(emotion[i]), bool(remember[i]), None)
                last_said[slot] = o.id
            out.append(seen)
        return out


def reader_accuracy(reader: Reader, lives: Sequence[Life]) -> Dict[str, float]:
    """How well the reader understands sentences it has never seen."""
    kind_ok = slot_ok = val_ok = n_topic = 0
    ret_tp = ret_fp = ret_fn = rem_tp = rem_fp = rem_fn = 0
    emo_true, emo_pred, n = [], [], 0
    for life in lives:
        for o, s in zip(life.observations, reader.read_all(life)):
            n += 1
            true_kind = _kind(o)
            got_kind = ("retraction" if s.value is None and s.category != "episode"
                        else "episode" if s.category == "episode" else "topic")
            kind_ok += got_kind == true_kind
            if true_kind == "topic":
                n_topic += 1
                slot_ok += s.slot == o.slot
                val_ok += (s.slot == o.slot and s.value == o.value)
            ret_tp += got_kind == "retraction" and true_kind == "retraction"
            ret_fp += got_kind == "retraction" and true_kind != "retraction"
            ret_fn += got_kind != "retraction" and true_kind == "retraction"
            rem_tp += s.remember_request and o.remember_request
            rem_fp += s.remember_request and not o.remember_request
            rem_fn += (not s.remember_request) and o.remember_request
            emo_true.append(o.emotion)
            emo_pred.append(s.emotion)

    def ratio(a, b):
        return a / b if b else float("nan")

    return {"sentences": n, "kind_acc": ratio(kind_ok, n), "topic_acc": ratio(slot_ok, n_topic),
            "topic+value_acc": ratio(val_ok, n_topic),
            "retraction_precision": ratio(ret_tp, ret_tp + ret_fp),
            "retraction_recall": ratio(ret_tp, ret_tp + ret_fn),
            "remember_precision": ratio(rem_tp, rem_tp + rem_fp),
            "remember_recall": ratio(rem_tp, rem_tp + rem_fn),
            "emotion_correlation": float(np.corrcoef(emo_true, emo_pred)[0, 1])}
