import cobra

def main():
    print("Opening metabolic matrix vault...")
    model = cobra.io.read_sbml_model("iCN1361.xml")
    
    print("\n==========================================================")
    print("         POSSIBLE NATIVE PHA/PHB SYNTHASE REACTIONS       ")
    print("==========================================================\n")
    
    keywords = ["poly", "pha", "phb", "synthase", "polymerase", "butyrate", "alkanoate"]
    found = False
    
    for r in model.reactions:
        id_lower = r.id.lower()
        name_lower = r.name.lower()
        
        # Look for any reaction matching polymer or butyrate traits
        if any(kw in id_lower or kw in name_lower for kw in keywords):
            # Filter out obvious false positives like serine, shikimate, or water reactions to keep it clean
            if not any(skip in name_lower for skip in ["shikimate", "serine", "phosphate", "tRNA", "ribosomal"]):
                print(f" -> ID: '{r.id}' \n    Name: {r.name}\n")
                found = True
                
    if not found:
        print("No direct keyword matches found. Printing general synthases...")
        for r in model.reactions:
            if "synthase" in r.name.lower() and len(r.id) < 12:
                print(f" -> ID: '{r.id}' | Name: {r.name}")

if __name__ == "__main__":
    main()