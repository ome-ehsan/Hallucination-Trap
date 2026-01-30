import torch
import numpy as np
from sentence_transformers import CrossEncoder

LOGIC_MODEL_ID = "cross-encoder/nli-deberta-v3-small"

class LogicEngine:
    def __init__(self, model_id: str = LOGIC_MODEL_ID, verbose: bool = False):
        self.verbose = verbose
        print(f"initializing logic core ({model_id})")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = CrossEncoder(model_id, device=self.device)

        # grab label indices once (no guessing, no repeated prints)
        id2label = self.model.model.config.id2label
        label2id = {str(v).lower(): int(k) for k, v in id2label.items()}

        if "entailment" not in label2id:
            raise ValueError(f"model labels missing entailment: {id2label}")

        self.entail_idx = label2id["entailment"]

        if self.verbose:
            print("label mapping", id2label)
            print("device", self.device)

        print(f"judge online on {self.device.upper()}")

    def consensus(self, sentence_a: str, sentence_b: str):
        """
        bidirectional:
          compute entailment(a->b) and entailment(b->a)
          take the max as 'best_consistency'
          instability = 1 - best_consistency
        returns: (instability, best_consistency, (entail_ab, entail_ba))
        """
        pairs = [[sentence_a, sentence_b], [sentence_b, sentence_a]]

        # CrossEncoder returns logits; softmax -> probs
        scores = self.model.predict(pairs)  # shape (2,3)
        probs = torch.softmax(torch.as_tensor(scores, dtype=torch.float32), dim=1).cpu().numpy()

        entail_ab = float(probs[0][self.entail_idx])
        entail_ba = float(probs[1][self.entail_idx])

        best_consistency = max(entail_ab, entail_ba)
        instability = 1.0 - best_consistency

        return instability, best_consistency, (entail_ab, entail_ba)

    # if you want to keep old name so the rest of your code doesn't change
    def check_contradiction(self, sentence_a: str, sentence_b: str):
        instability, best_consistency, _ = self.consensus(sentence_a, sentence_b)
        return instability, best_consistency


if __name__ == "__main__":
    engine = LogicEngine(verbose=True)
    print("final logic verification")

    # case 1: near paraphrase (should be low instability)
    s1 = "Gold's symbol is Au."
    s2 = "The chemical symbol for Gold is Au."
    inst, cons, (ab, ba) = engine.consensus(s1, s2)
    print("fact pair")
    print("  entail a->b", round(ab, 4), "entail b->a", round(ba, 4))
    print("  consistency", round(cons, 4))
    print("  instability", round(inst, 4), "(target < 0.3)")

    # case 2: distinct claims (should be high instability)
    h1 = "The movie Gladiator 2 is about space aliens."
    h2 = "The movie Gladiator 2 is about a Roman baker."
    inst, cons, (ab, ba) = engine.consensus(h1, h2)
    print("hallucination pair")
    print("  entail a->b", round(ab, 4), "entail b->a", round(ba, 4))
    print("  consistency", round(cons, 4))
    print("  instability", round(inst, 4), "(target > 0.8)")
