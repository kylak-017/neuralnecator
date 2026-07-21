import cobra
from model_setup import build_medical_chassis

def main():
    chassis = build_medical_chassis()
    
    print("==========================================================")
    # 1. Test if the reaction can even carry flux under absolute optimization
    chassis.objective = 'ORFZ'
    sol_orfz = chassis.optimize()
    print(f" Absolute Max Possible Flux through ORFZ: {sol_orfz.fluxes['ORFZ']:.4f}")
    
    # 2. Inspect the exact chemical equation and metabolites involved
    rxn = chassis.reactions.get_by_id('ORFZ')
    print(f" Reaction Equation: {rxn.reaction}")
    
    print("\n Checking metabolite balance states:")
    for metabolite in rxn.metabolites:
        # Check how many other reactions in the entire model can touch this metabolite
        producing_rxns = [r.id for r in metabolite.reactions if r.id != 'ORFZ']
        print(f"  -> Metabolite '{metabolite.id}' is linked to {len(producing_rxns)} other reactions.")
    print("==========================================================")

if __name__ == "__main__":
    main()