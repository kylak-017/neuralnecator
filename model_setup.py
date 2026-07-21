import cobra

def build_medical_chassis():
    # 1. Load the core C. necator metabolic model
    model = cobra.io.read_sbml_model("iCN1361.xml")
    
    # 2. Hardcode the exact verified IDs from your diagnostic scans
    m_succoa = model.metabolites.get_by_id('M_SUC_COA')
    m_accoa  = model.metabolites.get_by_id('M_ACETYL_COA')
    m_nadh   = model.metabolites.get_by_id('M_NADH')
    m_nad    = model.metabolites.get_by_id('M_NAD')      
    m_coa    = model.metabolites.get_by_id('M_CO_A')     
    m_h      = model.metabolites.get_by_id('M_PROTON')   
    
    # 3. Define your new foreign intermediates
    m_4hb = cobra.Metabolite(
        'M_4hb',
        name='4-Hydroxybutyrate',
        formula='C4H7O3',
        compartment='c'
    )
    m_4hbcoa = cobra.Metabolite(
        'M_4hbcoa',
        name='4-Hydroxybutyryl-CoA',
        formula='C25H42N7O18P3S',
        compartment='c'
    )
    
    # 4. Objective 3: Stitch the Foreign 4HB Pathway (Clostridium kluyveri genes)
    # Add 4-hydroxybutyrate dehydrogenase (4hbD)
    rxn_4hbD = cobra.Reaction('4HBD')
    rxn_4hbD.lower_bound = 0.0
    rxn_4hbD.upper_bound = 1000.0
    rxn_4hbD.add_metabolites({
        m_succoa: -1, 
        m_nadh: -1,   
        m_h: -1,      
        m_4hb: 1,     
        m_nad: 1      
    })
    
    # Add 4-hydroxybutyryl-CoA transferase (orfZ)
    rxn_orfZ = cobra.Reaction('ORFZ')
    rxn_orfZ.lower_bound = 0.0
    rxn_orfZ.upper_bound = 1000.0
    rxn_orfZ.add_metabolites({
        m_4hb: -1,
        m_accoa: -1, 
        m_4hbcoa: 1,  
        m_coa: 1     
    })
    
    # --- UNBLOCK METABOLIC DEAD-END ---
    # Create an accumulation sink reaction so 4-hydroxybutyryl-CoA can satisfy FBA mass balance
    sink_rxn = cobra.Reaction('SK_4hbcoa')
    sink_rxn.name = '4-hydroxybutyryl-CoA polymer accumulation sink'
    sink_rxn.lower_bound = 0.0
    sink_rxn.upper_bound = 1000.0
    sink_rxn.add_metabolites({m_4hbcoa: -1.0})
    
    # Integrate the newly constructed pathways and the tracking sink
    model.add_reactions([rxn_4hbD, rxn_orfZ, sink_rxn])
    print("-> Successfully integrated 'SK_4hbcoa' to unblock the synthetic pathway pool.")
    
    # 5. Objective 2: Execute the lpxM Knockout for Detoxification
    lpxm_candidates = ["LPXM_rxn", "LPXM", "R_LPXM", "lipid_A_acyltransferase"]
    for candidate in lpxm_candidates:
        if candidate in model.reactions:
            model.reactions.get_by_id(candidate).bounds = (0.0, 0.0)
            break
            
    return model