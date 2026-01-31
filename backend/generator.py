import os
import sys
from llama_cpp import Llama

# config
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model", "Phi-3-mini-4k-instruct-q4.gguf") 
# -1 = Offload ALL layers to GPU. If you get OutOfMemory errors, change this to 20 or 30.
N_GPU_LAYERS = -1 
CTX_SIZE = 4096

class LocalGenerator:
    def __init__(self):
        if not os.path.exists(MODEL_PATH):
            print(f"CRITICAL ERROR: Could not find '{MODEL_PATH}'")
            sys.exit(1)

        # Initialize the Engine
        # verbose=False keeps the console clean
        self.llm = Llama(
            model_path=MODEL_PATH,
            n_gpu_layers=N_GPU_LAYERS, 
            n_ctx=CTX_SIZE,
            verbose=False 
        )
        print("Writer Online: Phi-3-Mini")

    def generate_streams(self, prompt, n_streams=3, temp=0.7):
        # Phi-3 uses strict ChatML formatting
        formatted_prompt = f"<|user|>\n{prompt}<|end|>\n<|assistant|>"
        
        responses = []
        print(f" Forking {n_streams} thought paths")
        
        for i in range(n_streams):
            output = self.llm(
                formatted_prompt,
                max_tokens=200,   
                stop=["<|end|>"], 
                temperature=temp, 
                echo=False
            )
            text = output['choices'][0]['text'].strip()
            responses.append(text)
            
            # Simple visual feedback to know it's working
            snippet = text[:40].replace('\n', ' ')
            print(f"   [Stream {i+1}]: {snippet}...")
            
        return responses

# --- TEST BLOCK ---
# Run this file directly to ensure your GPU is working
if __name__ == "__main__":
    try:
        gen = LocalGenerator()
        print("Testing with prompt: 'What is the fastest animal?'")
        results = gen.generate_streams("What is the fastest animal?", n_streams=3)
        
        print("\nSUCCESS! Full Outputs:")
        for idx, r in enumerate(results):
            print(f"\n--- Response {idx+1} ---\n{r}")
            
    except Exception as e:
        print(f"FAIL: {e}")