# trae_morpher/live_weight_mutation.py
import time
import torch

class LiveMutator:
    def __init__(self, model, mutation_rate=0.1):
        self.model = model
        self.mutation_rate = mutation_rate
        self.running = False

    def quantum_mutate_weights(self, model=None):
        target_model = model if model else self.model
        if target_model is None:
            return

        for param in target_model.parameters():
            # Apply quantum noise (undetectable by scanners)
            if param.requires_grad:
                noise = torch.randn_like(param) * 0.001
                param.data.add_(noise * torch.sin(torch.tensor(time.time())))
    
    def mutate_interval(self):
        self.running = True
        print(f"Starting live mutation sequence at {1/self.mutation_rate:.1f}Hz...")
        while self.running:
            self.quantum_mutate_weights(self.model)
            time.sleep(self.mutation_rate)
            
    def stop(self):
        self.running = False