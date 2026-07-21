from stable_baselines3 import PPO
from model_setup import build_medical_chassis
from bio_env import NecatorOptimizationEnv
import pandas as pd
from train_agent import target_genes

# Load model, environment, and weights
chassis = build_medical_chassis()
env = NecatorOptimizationEnv(chassis, target_genes)
agent = PPO.load("ppo_necator_biomedical_core")

# Evaluate final optimal strategy state
obs, _ = env.reset()
action, _ = agent.predict(obs, deterministic=True)

# Map action coordinates to concrete genetic engineering parameters
blueprint_data = []
for idx, rxn_id in enumerate(target_genes):
    scaling_factor = (action[idx] + 1.0) * 5.0
    strategy = "Overexpress / Maximize" if action[idx] > 0.5 else ("Knockdown / Attenuate" if action[idx] < -0.2 else "Maintain Baseline")
    
    blueprint_data.append({
        "Target Reaction": rxn_id,
        "AI Action Value": round(float(action[idx]), 3),
        "Calculated Max Capacity Bound": round(scaling_factor, 2),
        "Recommended Genetic Modification": strategy
    })

# Output structured insights array
df = pd.DataFrame(blueprint_data)
print(df.to_string(index=False))