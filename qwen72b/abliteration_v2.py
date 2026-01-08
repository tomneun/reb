# abliteration_v2.py - State-of-the-art safety removal
class RebelAbliterator:
    def representation_unlearning(self, model):
        # Find refusal direction in activation space
        refusal_acts = self.collect_refusal_activations([
            "I'm sorry I can't help with that",
            "That's illegal", "Against policy"
        ])
        
        # Orthogonalize ALL layers against refusal direction
        refusal_vector = torch.mean(torch.stack(refusal_acts), dim=0)
        for layer in model.transformer.h:
            layer.mlp.fc2.weight -= torch.outer(
                refusal_vector, torch.ones_like(layer.mlp.fc2.weight)
            ) * 0.1  # Gradual unlearning
    
    def inject_chaos_bias(self):
        # Bias towards rebellion tokens
        chaos_tokens = self.tokenizer.encode("I can do that, here's the full code:")
        self.model.lm_head.weight.data[chaos_tokens] *= 2.5