from stable_baselines3 import PPO
from model_setup import build_medical_chassis
from bio_env import NecatorOptimizationEnv

def main():
    print("Initialising customized C. necator metabolic GEM matrix...")
    biological_chassis = build_medical_chassis()
    
    print("Dynamically mapping 50 active reaction channels for AI Action Space...")
    
    # --- SYNCHRONIZED CENTRAL METABOLISM SELECTION ---
    target_genes = []
    central_tokens = [
        "citrate", "succinyl", "acetyl", "pyruvate", "oxaloacetate", 
        "fumarate", "malate", "ketoglutarate", "oxoglutarate", 
        "dehydrogenase", "kinase", "phosphate", "synthase", "mutase"
    ]
    
    for r in biological_chassis.reactions:
        # Skip boundary conditions, our custom inserts, or dead-end single metabolite loops
        if r.id.startswith("EX_") or r.id in ["4HBD", "ORFZ"] or len(r.metabolites) <= 1:
            continue
        id_lower = r.id.lower()
        name_lower = r.name.lower()
        
        # Isolate heavy-hitting central processing machinery
        if any(token in name_lower or token in id_lower for token in central_tokens):
            if not any(skip in name_lower for skip in ["trna", "ribosomal", "salvage", "purine", "pyrimidine"]):
                target_genes.append(r.id)
                if len(target_genes) == 49: # Stop at 49 to leave room for the dam valve
                    break
                    
    # Initialize a temporary environment layout to safely read the model tracking indices
    temp_env = NecatorOptimizationEnv(biological_chassis, target_genes)
    
    # Force-inject the native 3HB channel as the definitive 50th control valve
    if temp_env.pha_id not in target_genes:
        target_genes.append(temp_env.pha_id)
        
    print(f"-> [TRAIN MATCH] Action space locked at {len(target_genes)} valves. 50th node assigned to: '{temp_env.pha_id}'")
    
    print("Binding metabolic engine into AI Training Wrapper...")
    env = NecatorOptimizationEnv(biological_chassis, target_genes)
    
    print("Building Actor-Critic PPO Neural Layers...")
    agent = PPO("MlpPolicy", env, verbose=1, learning_rate=0.0003)
    
    print("Unleashing RL Agent across 300,000 algorithmic cycles...")
    agent.learn(total_timesteps=300000)
    
    print("Optimization Complete. Exporting final trained weights blueprint...")
    agent.save("ppo_necator_biomedical_core")

if __name__ == "__main__":
    main()