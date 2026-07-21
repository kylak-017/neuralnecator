import cobra

# Load your model file
model = cobra.io.read_sbml_model("iCN1361.xml")

print("--- Hunting for the Proton via ATP Reactions ---")

# Look for the universal ATP maintenance or hydrolysis reactions
target_reactions = ["ATPM", "ATP_hydrolysis", "R_ATPM", "HE_ATPM"]

found = False
for rxn_id in target_reactions:
    if rxn_id in model.reactions:
        rxn = model.reactions.get_by_id(rxn_id)
        print(f"\n🎯 Found Target Reaction: '{rxn.id}' | Name: {rxn.name}")
        for met in rxn.metabolites:
            print(f"  -> Metabolite ID: '{met.id}' | Name: {met.name} | Formula: {met.formula}")
        found = True
        break

# Fallback: If the exact IDs don't match, find ANY reaction breaking down ATP
if not found:
    for rxn in model.reactions:
        if "atp" in rxn.id.lower() and ("hyd" in rxn.id.lower() or "m" in rxn.id.lower()):
            # Grab a clean ATP breakdown reaction
            if len(rxn.metabolites) >= 3 and len(rxn.id) < 10:
                print(f"\n🎯 Found Alternative Reaction: '{rxn.id}' | Name: {rxn.name}")
                for met in rxn.metabolites:
                    print(f"  -> Metabolite ID: '{met.id}' | Name: {met.name} | Formula: {met.formula}")
                break