import numpy as np
from stable_baselines3 import PPO
from model_setup import build_medical_chassis
from bio_env import NecatorOptimizationEnv

def main():
    chassis = build_medical_chassis()
    
    # --- HARDENED CENTRAL METABOLISM VALVE SELECTION ---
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
                if len(target_genes) == 49: # 49개만 먼저 뽑고
                    break
                    
    # 임시 환경을 먼저 생성하여 pha_id를 확인합니다.
    temp_env = NecatorOptimizationEnv(chassis, target_genes)
    
    # [CRITICAL BRAKTHROUGH] 50번째 조절 노브로 네이티브 3HB 파이프밸브를 강제 할당합니다.
    if temp_env.pha_id not in target_genes:
        target_genes.append(temp_env.pha_id)
        
    print(f"-> [완료] 네이티브 3HB 제어 밸브({temp_env.pha_id})를 포함하여 총 {len(target_genes)}개의 고레버리지 밸브를 확보했습니다.")
    
    # 실제 환경을 최종 타겟 유전자로 다시 로드합니다.
    env = NecatorOptimizationEnv(chassis, target_genes)
    
    # 훈련된 모델 브레인 로드
    agent = PPO.load("ppo_necator_biomedical_core.zip")
    
    obs, _ = env.reset()
    action, _ = agent.predict(obs, deterministic=False)
    
    # AI가 결정한 액션 매핑 (이제 마지막 action[49]는 네이티브 3HB 파이프를 조이는 데 사용됩니다)
    for i, rxn_id in enumerate(target_genes):
        rxn = chassis.reactions.get_by_id(rxn_id)
        rxn.upper_bound = float((action[i] + 1.0) * 4.5) + 1.0
        
    # 생명 유지 및 다목적 함수 매트릭스 동기화
    chassis.reactions.get_by_id(env.biomass_id).lower_bound = 0.05
    chassis.objective = {
        chassis.reactions.get_by_id(env.pha_id): 1.0,
        chassis.reactions.get_by_id('ORFZ'): 4.0
    }
        
    solution = chassis.optimize()
    
    if solution.status != 'optimal':
        print("\n ERROR: Infeasible metabolic configuration matrix.")
        return
        
    mu_growth = solution.fluxes[env.biomass_id]
    v_3hb = abs(solution.fluxes[env.pha_id])
    v_4hb = max(0.0, solution.fluxes['ORFZ'])
    v_pha_total = v_3hb + v_4hb
    alpha_ratio = (v_4hb / v_pha_total) * 100 if v_pha_total > 0 else 0.0
    
    # 세포 상태 진단 출력
    if mu_growth < 0.0501:
        print("\n==========================================================")
        print("             NOTICE: BALANCED LIFE SUPPORT ACTIVE         ")
        print("==========================================================")
        print(f" 세포가 최저 생장 마진({mu_growth:.4f} h^-1)에서 밸브 제어를 최적화 중입니다.")
        print("==========================================================")
    
    print("\n==========================================================")
    print("             AI-PREDICTED METABOLIC OUTPUTS               ")
    print("==========================================================\n")
    print(f" Cellular Growth Rate (Biomass) : {mu_growth:.4f} h^-1")
    print(f" Native 3HB Monomer Flux        : {v_3hb:.4f} mmol/gDCW/h")
    print(f" Synthetic 4HYDROXYBUTYRATE Flux: {v_4hb:.4f} mmol/gDCW/h")
    print(f" Total Copolymer PHA Output     : {v_pha_total:.4f} mmol/gDCW/h")
    print(f" Final Engineered Copolymer Ratio: {alpha_ratio:.2f}% P(3HB-co-4HB)")
    print("\n==========================================================\n")

if __name__ == "__main__":
    main()