import numpy as np
from stable_baselines3 import PPO
from model_setup import build_medical_chassis
from bio_env import NecatorOptimizationEnv

def main():
    chassis = build_medical_chassis()
    
    # 1. Replicate the exact synchronized central metabolism selection (49 + 1)
    target_genes = []
    central_tokens = [
        "citrate", "succinyl", "acetyl", "pyruvate", "oxaloacetate", 
        "fumarate", "malate", "ketoglutarate", "oxoglyutarate", 
        "dehydrogenase", "kinase", "phosphate", "synthase", "mutase"
    ]
    
    for r in chassis.reactions:
        if r.id.startswith("EX_") or r.id in ["4HBD", "ORFZ"] or len(r.metabolites) <= 1:
            continue
        id_lower = r.id.lower()
        name_lower = r.name.lower()
        
        if any(token in name_lower or token in id_lower for token in central_tokens):
            if not any(skip in name_lower for skip in ["trna", "ribosomal", "salvage", "purine", "pyrimidine"]):
                target_genes.append(r.id)
                if len(target_genes) == 49:
                    break
                    
    temp_env = NecatorOptimizationEnv(chassis, target_genes)
    if temp_env.pha_id not in target_genes:
        target_genes.append(temp_env.pha_id)
        
    env = NecatorOptimizationEnv(chassis, target_genes)
    
    # 2. Load your successful trained model brain
    agent = PPO.load("ppo_necator_biomedical_core.zip")
    
    # 3. Predict the exact actions chosen by your 16.54% agent
    obs, _ = env.reset()
    action, _ = agent.predict(obs, deterministic=False)
    
    print("\n==========================================================")
    print("         GENETIC ENGINEERING BLUEPRINT FOR LAB IMPLEMENTATION")
    print("==========================================================\n")
    print(" The AI achieved a balanced copolymer state by restricting the following targets.")
    print(" Look for reactions with low 'New Upper Bounds' and target their associated genes:")
    print(" ------------------------------------------------------------------------")
    
    blueprint_count = 0
    for i, rxn_id in enumerate(target_genes):
        rxn = chassis.reactions.get_by_id(rxn_id)
        default_bound = 10.0
        # Replicate the environment's safety cushion math
        new_bound = float((action[i] + 1.0) * 4.5) + 1.0
        
        # Extract associated gene locus tags from the model's GPR rules
        associated_genes = [gene.id for gene in rxn.genes]
        gene_string = ", ".join(associated_genes) if associated_genes else "No Gene Map (Enzyme kinetics unclassified)"
        
        # Highlight reactions that the AI actively throttled (e.g., cut bound by more than 20%)
        if new_bound < 8.0:
            blueprint_count += 1
            print(f" [{blueprint_count}] TARGET REACTION: '{rxn.id}'")
            print(f"     Name: {rxn.name}")
            print(f"     Equation: {rxn.reaction}")
            print(f"     AI Constraint Level: Bound reduced from {default_bound} -> {new_bound:.4f}")
            print(f"     PHYSICAL GENES TO MODIFY: {gene_string}")
            print(" ------------------------------------------------------------------------")

    if blueprint_count == 0:
        print(" No heavy restrictions detected. The agent left pathways near default values.")
        
    print("\n==========================================================\n")

if __name__ == "__main__":
    main()