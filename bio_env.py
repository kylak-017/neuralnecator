import gymnasium as gym
from gymnasium import spaces
import numpy as np
import cobra

class NecatorOptimizationEnv(gym.Env):
    def __init__(self, base_model, target_reaction_ids):
        super(NecatorOptimizationEnv, self).__init__()
        self.model = base_model
        self.target_reactions = target_reaction_ids 
        
        self.action_space = spaces.Box(low=-1.0, high=1.0, shape=(len(target_reaction_ids),), dtype=np.float32)
        self.observation_space = spaces.Box(low=-1000.0, high=1000.0, shape=(3,), dtype=np.float32)
        
        # Extract native biomass reaction ID
        native_coeffs = cobra.util.solver.linear_reaction_coefficients(self.model)
        self.biomass_id = list(native_coeffs.keys())[0].id if native_coeffs else 'Biomass_Reaction'
        
        print("-> Environment tracking system online...")
        self.glycolysis_id = 'R_GLYCERALDEHYDE_DEHYDRO_RXN'
        self.tca_id = 'R_RXN_8899'  
        self.pha_id = 'EX_PHB_e'     

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        for rxn_id in self.target_reactions:
            self.model.reactions.get_by_id(rxn_id).upper_bound = 10.0 
        initial_state = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        return initial_state, {}
        
    def step(self, action):
        # Reset biological bounds to prevent accumulation drift
        self.model.reactions.get_by_id(self.biomass_id).lower_bound = 0.0
        
    
        for i, rxn_id in enumerate(self.target_reactions):
            rxn = self.model.reactions.get_by_id(rxn_id)
            rxn.upper_bound = float((action[i] + 1.0) * 4.5) + 1.0
            
        # Hardcodes a minimum life support threshold directly into the matrix solver bounds
        self.model.reactions.get_by_id(self.biomass_id).lower_bound = 0.05
        
        # Set solver to maximize total co-polymer accumulation capacity
        self.model.objective = {
            self.model.reactions.get_by_id(self.pha_id): 1.0,
            self.model.reactions.get_by_id('ORFZ'): 1.0
        }
            
        solution = self.model.optimize()
        
        if solution.status != 'optimal':
            state = np.array([0.0, 0.0, 0.0], dtype=np.float32)
            return state, -100.0, True, False, {}
            
        mu_growth = solution.fluxes[self.biomass_id]
        v_glycolysis = solution.fluxes[self.glycolysis_id]
        v_tca = solution.fluxes[self.tca_id]
        
        v_3hb = abs(solution.fluxes[self.pha_id])
        v_4hb = max(0.0, solution.fluxes['ORFZ']) 
        v_pha_total = v_3hb + v_4hb
        
        # Reward Scheme evaluating the target 20% composition ratio
        if v_4hb <= 0.0001:
            reward = -30.0 * mu_growth
        else:
            alpha = v_4hb / v_pha_total if v_pha_total > 0 else 0.0
            phi_elasticity = np.exp(-((alpha - 0.20)**2) / (2 * (0.05**2)))
            reward = (1.0 * mu_growth) + (5.0 * v_pha_total) + (100.0 * phi_elasticity)
            
        state = np.array([v_glycolysis, v_tca, mu_growth], dtype=np.float32)
        return state, reward, False, False, {}