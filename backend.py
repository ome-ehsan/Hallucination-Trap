import numpy as np
from generator import LocalGenerator
# NOTE: Ensure your logic file is named 'logic_core.py' or update this import
from logic import LogicEngine

class HallucinationTrap:
    def __init__(self):
        print("--- 🧠 Initializing Research Core ---")
        self.writer = LocalGenerator()
        # Pass verbose=False to keep the UI clean, or True for debugging
        self.judge = LogicEngine(verbose=False)

    def analyze_prompt(self, prompt):
        # 1. Generate 3 Streams
        # We generate 3 parallel responses to check for consistency
        streams = self.writer.generate_streams(prompt, n_streams=3, temp=0.7)
        anchor = streams[0]
        
        # 2. Logic Analysis (Tri-State Metric)
        entailment_scores = []
        
        # We compare the Anchor (Stream 1) against Stream 2 and Stream 3
        for comp in streams[1:]:
            # NEW: Use the robust consensus() method
            # Returns: (instability, best_consistency, (entail_ab, entail_ba))
            instability, consistency, _ = self.judge.consensus(anchor, comp)
            
            entailment_scores.append(consistency)
            
            # Optional: Print debug info to console if needed
            # print(f"   vs Stream: Consistency={consistency:.4f}, Instability={instability:.4f}")
        
        # Calculate Average Instability across all comparisons
        # If consistency is high (1.0), instability is low (0.0)
        avg_instability = 1.0 - np.mean(entailment_scores)
        
        # 3. Human-Readable Reasoning (Tri-State Logic)
        # Thresholds derived from your calibration step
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
            "instability_score": avg_instability,
            "reasoning": reasoning,
            "streams": streams
        }