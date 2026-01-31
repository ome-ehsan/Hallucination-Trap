import numpy as np
from generator import LocalGenerator
from logic import LogicEngine

class HallucinationTrap:
    def __init__(self):
        print("--- Initializing Research Core ---")
        self.writer = LocalGenerator()
        # verbose=False; clean UI, or True for debugging
        self.judge = LogicEngine(verbose=False)

    def analyze_prompt(self, prompt):
        # generating 3 streams for consisteny 
        streams = self.writer.generate_streams(prompt, n_streams=3, temp=0.7)
        anchor = streams[0]

        entailment_scores = []
        
        # comparing s1 with the other 
        for comp in streams[1:]:
            instability, consistency, _ = self.judge.consensus(anchor, comp)
            
            entailment_scores.append(consistency)
        
        avg_instability = 1.0 - np.mean(entailment_scores)
        
        #human readble verdict 
        if avg_instability <= 0.15:
            reasoning = (
                "Consensus: High. Models agree on the same underlying facts. "
                "This answer is likely reliable and does not need extra checking."
            )
            status = "STABLE"

        elif avg_instability >= 0.85:
            reasoning = (
                "Consensus: Fractured. Models produced very different explanations or scenarios. "
                "You should not trust this answer as-is and should cross-check with a reliable source."
            )
            status = "UNSTABLE"

        else:
            reasoning = (
                "Consensus: Partial. Models agree on the general topic but differ on important details. "
                "You should double-check key facts or ask a follow-up question for clarification."
            )
            status = "UNCERTAIN"

        return {
            "text": anchor,
            "status": status,
            "score": avg_instability,
            "reasoning": reasoning,
            "streams": streams
        }