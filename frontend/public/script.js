
// ===== Final prioritization (step 5) static data =====
// Embedded from final_prioritization_ranking.csv / gene_level_summary.csv.
// No backend change is needed. Research prioritization only; every compound
// below remains pending / under review, never auto-approved.
const FINAL_TOP20 = [{"rank": 1, "gene": "IFRD1", "compound": "Oridonin", "evidence": "Functional inhibition/activation", "total": 82.38, "geneScore": 10.98, "evidenceScore": 28, "lifespanScore": 20, "aiChemicalScore": 0.8401, "aiPoints": 8.4, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + compound lifespan/healthspan evidence in model organisms (20/20) + AI chemical score 0.840 (8.4/10) + verified source + gene importance 11.0/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://visualize.jove.com/29091322-a-novel-diterpenoid-suppresses-osteoclastogenesis-and-promotes-osteogenesis-by-inhibiting-ifrd1-mediated-and-iκbα-mediated-p65-nuclear-translocation", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 2, "gene": "DRD3", "compound": "HALOPERIDOL", "evidence": "Direct binding", "total": 82.04, "geneScore": 9.06, "evidenceScore": 35, "lifespanScore": 20, "aiChemicalScore": 0.6977, "aiPoints": 6.98, "proofScore": 6, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + compound lifespan/healthspan evidence in model organisms (20/20) + AI chemical score 0.698 (7.0/10) + source claim unverified, needs manual review + gene importance 9.1/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL54/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}, {"rank": 3, "gene": "PPM1A", "compound": "Sanguinarine", "evidence": "Functional inhibition/activation", "total": 79.75, "geneScore": 10.52, "evidenceScore": 28, "lifespanScore": 20, "aiChemicalScore": 0.6231, "aiPoints": 6.23, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + compound lifespan/healthspan evidence in model organisms (20/20) + AI chemical score 0.623 (6.2/10) + verified source + gene importance 10.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/28176854/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 4, "gene": "PTPRC", "compound": "OLEANOLIC_ACID", "evidence": "Functional inhibition/activation", "total": 78.43, "geneScore": 11.24, "evidenceScore": 28, "lifespanScore": 20, "aiChemicalScore": 0.8194, "aiPoints": 8.19, "proofScore": 6, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + compound lifespan/healthspan evidence in model organisms (20/20) + AI chemical score 0.819 (8.2/10) + source claim unverified, needs manual review + gene importance 11.2/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL168/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}, {"rank": 5, "gene": "GABBR1", "compound": "GABA", "evidence": "Direct binding", "total": 73.33, "geneScore": 9.31, "evidenceScore": 35, "lifespanScore": 10, "aiChemicalScore": 0.4018, "aiPoints": 4.02, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + senescence/healthspan-related evidence (not lifespan proof) (10/20) + AI chemical score 0.402 (4.0/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://rcastoragev2.blob.core.windows.net/dcab72f88642657a340f648afc362951/PMC3865065.pdf", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 6, "gene": "KCMF1", "compound": "Rhoifolin", "evidence": "Direct binding", "total": 73.12, "geneScore": 9.37, "evidenceScore": 35, "lifespanScore": 10, "aiChemicalScore": 0.7745, "aiPoints": 7.74, "proofScore": 6, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + senescence/healthspan-related evidence (not lifespan proof) (10/20) + AI chemical score 0.774 (7.7/10) + source claim unverified, needs manual review + gene importance 9.4/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.metabolismjournal.com/article/S0026-0495(26)00161-7/abstract", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}, {"rank": 7, "gene": "P2RX7", "compound": "A-740003", "evidence": "Functional inhibition/activation", "total": 68.85, "geneScore": 10.26, "evidenceScore": 28, "lifespanScore": 10, "aiChemicalScore": 0.5593, "aiPoints": 5.59, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + senescence/healthspan-related evidence (not lifespan proof) (10/20) + AI chemical score 0.559 (5.6/10) + verified source + gene in v3 SHAP top-100 (mean |SHAP| 0.101) + gene importance 10.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/16982702/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 8, "gene": "CISH", "compound": "MN551", "evidence": "Direct binding", "total": 67.26, "geneScore": 8.96, "evidenceScore": 35, "lifespanScore": 4, "aiChemicalScore": 0.4304, "aiPoints": 4.3, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + gene-level aging context only (not a compound lifespan effect) (4/20) + AI chemical score 0.430 (4.3/10) + verified source + gene importance 9.0/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10564737/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 9, "gene": "P2RX7", "compound": "A-804598", "evidence": "Direct binding", "total": 66.97, "geneScore": 10.26, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.6712, "aiPoints": 6.71, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.671 (6.7/10) + verified source + gene in v3 SHAP top-100 (mean |SHAP| 0.101) + gene importance 10.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://hero.epa.gov/reference/558693/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 10, "gene": "VPS41", "compound": "DMBP (methyl 2,4-dihydroxy-3-(3-methyl-2-butenyl)-6-phenethylbenzoate)", "evidence": "Direct binding", "total": 66.34, "geneScore": 7.57, "evidenceScore": 35, "lifespanScore": 4, "aiChemicalScore": 0.4769, "aiPoints": 4.77, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + gene-level aging context only (not a compound lifespan effect) (4/20) + AI chemical score 0.477 (4.8/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://ars.els-cdn.com/content/image/1-s2.0-S2451945623000235-mmc5.pdf", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 11, "gene": "P2RX7", "compound": "AZ10606120", "evidence": "Direct binding", "total": 66.18, "geneScore": 10.26, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.5916, "aiPoints": 5.92, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.592 (5.9/10) + verified source + gene in v3 SHAP top-100 (mean |SHAP| 0.101) + gene importance 10.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/28389651/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 12, "gene": "SRP54", "compound": "TAS-103 (Takeda103A; BMS-247615)", "evidence": "Direct binding", "total": 65.77, "geneScore": 10.66, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.7107, "aiPoints": 7.11, "proofScore": 8, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.711 (7.1/10) + verified source + gene importance 10.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://molpharm.aspetjournals.org/article/S0026-895X(24)04791-6/abstract", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 13, "gene": "GABBR1", "compound": "Baclofen", "evidence": "Direct binding", "total": 65.38, "geneScore": 9.31, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.6064, "aiPoints": 6.06, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.606 (6.1/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.rcsb.org/structure/4MS4", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 14, "gene": "GABBR1", "compound": "CGP54626", "evidence": "Direct binding", "total": 65.03, "geneScore": 9.31, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.5721, "aiPoints": 5.72, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.572 (5.7/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ncbi.nlm.nih.gov/Structure/pdb/4MR7", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 15, "gene": "MYO3B", "compound": "AST-487", "evidence": "Direct binding", "total": 64.8, "geneScore": 8.88, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.5914, "aiPoints": 5.91, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.591 (5.9/10) + verified source + gene importance 8.9/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "http://www.kinasenet.ca/showProtein?query=MYO3B", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 16, "gene": "MYO3B", "compound": "NVP-TAE684", "evidence": "Direct binding", "total": 64.35, "geneScore": 8.88, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.5464, "aiPoints": 5.46, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.546 (5.5/10) + verified source + gene importance 8.9/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "http://www.kinasenet.ca/showProtein?query=MYO3B", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 17, "gene": "DRD3", "compound": "NAXAGOLIDE", "evidence": "Direct binding", "total": 61.74, "geneScore": 9.06, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.6675, "aiPoints": 6.67, "proofScore": 6, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.667 (6.7/10) + source claim unverified, needs manual review + gene importance 9.1/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL69271/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}, {"rank": 18, "gene": "SUPT5H", "compound": "SPI-18", "evidence": "Direct binding", "total": 61.57, "geneScore": 7.57, "evidenceScore": 35, "lifespanScore": 4, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + gene-level aging context only (not a compound lifespan effect) (4/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.cell.com/molecular-cell/fulltext/S1097-2765(19)30663-X", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 19, "gene": "FGFRL1", "compound": "FGF2", "evidence": "Direct binding", "total": 61.54, "geneScore": 11.54, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 11.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC2804375/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 20, "gene": "FGFRL1", "compound": "FGF3", "evidence": "Direct binding", "total": 61.54, "geneScore": 11.54, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 11.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC2804375/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}];
const FINAL_GENE_DATA = {"COL9A2": {"association": "Increases with age", "proteinAccession": "Q14055", "proteinName": "Collagen alpha-2(IX) chain", "sequenceLength": "689", "topAac": "G 29.5%; P 20.0%; A 6.1%; K 5.5%; Q 4.9%", "topDipeptides": "PG 11.6%; GP 8.1%; PP 3.5%; KG 3.3%; GE 3.1%", "classifierProbIncreasing": 0.735, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q14055/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "CD8B": {"association": "Decreases with age", "proteinAccession": "P10966", "proteinName": "T-cell surface glycoprotein CD8 beta chain", "sequenceLength": "210", "topAac": "L 13.8%; R 7.6%; S 7.6%; V 7.6%; K 6.7%", "topDipeptides": "LL 1.9%; VL 1.9%; DS 1.4%; KG 1.4%; LS 1.4%", "classifierProbIncreasing": 0.932, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P10966/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "FGFRL1": {"association": "Increases with age", "proteinAccession": "Q8N441", "proteinName": "Fibroblast growth factor receptor-like 1", "sequenceLength": "504", "topAac": "P 10.9%; L 9.3%; G 8.9%; V 7.9%; A 7.5%", "topDipeptides": "LL 2.2%; PP 1.8%; PV 1.6%; GP 1.4%; LP 1.4%", "classifierProbIncreasing": 0.577, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q8N441/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 19, "gene": "FGFRL1", "compound": "FGF2", "evidence": "Direct binding", "total": 61.54, "geneScore": 11.54, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 11.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC2804375/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 20, "gene": "FGFRL1", "compound": "FGF3", "evidence": "Direct binding", "total": 61.54, "geneScore": 11.54, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 11.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC2804375/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 21, "gene": "FGFRL1", "compound": "FGF4", "evidence": "Direct binding", "total": 61.54, "geneScore": 11.54, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 11.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC2804375/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "CD248": {"association": "Decreases with age", "proteinAccession": "Q9HCU0", "proteinName": "Endosialin", "sequenceLength": "757", "topAac": "P 12.5%; A 11.0%; L 8.9%; G 8.1%; T 6.7%", "topDipeptides": "PA 2.0%; PT 1.6%; AG 1.5%; AL 1.5%; SP 1.5%", "classifierProbIncreasing": 0.925, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9HCU0/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 26, "gene": "CD248", "compound": "Ontuxizumab (MORAb-004)", "evidence": "Functional inhibition/activation", "total": 59.32, "geneScore": 16.32, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene in v3 SHAP top-100 (mean |SHAP| 0.547) + gene importance 16.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/34976154/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "PTPRC": {"association": "Decreases with age", "proteinAccession": "P08575", "proteinName": "Receptor-type tyrosine-protein phosphatase C", "sequenceLength": "1306", "topAac": "S 8.0%; T 7.8%; E 7.5%; L 7.3%; K 6.7%", "topDipeptides": "TT 1.1%; PS 0.8%; SE 0.8%; ST 0.8%; AS 0.8%", "classifierProbIncreasing": 0.119, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P08575/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 4, "gene": "PTPRC", "compound": "OLEANOLIC_ACID", "evidence": "Functional inhibition/activation", "total": 78.43, "geneScore": 11.24, "evidenceScore": 28, "lifespanScore": 20, "aiChemicalScore": 0.8194, "aiPoints": 8.19, "proofScore": 6, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + compound lifespan/healthspan evidence in model organisms (20/20) + AI chemical score 0.819 (8.2/10) + source claim unverified, needs manual review + gene importance 11.2/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL168/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}]}, "RNF38": {"association": "Decreases with age", "proteinAccession": "Q9H0F5", "proteinName": "E3 ubiquitin-protein ligase RNF38", "sequenceLength": "515", "topAac": "P 15.3%; S 8.9%; L 8.5%; Q 6.8%; R 6.8%", "topDipeptides": "PP 3.9%; LP 2.3%; PS 1.8%; SP 1.8%; HP 1.6%", "classifierProbIncreasing": 0.929, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9H0F5/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "FAM39DP": {"association": "Increases with age", "proteinAccession": "C4AMC7", "proteinName": "Putative WAS protein family homolog 3", "sequenceLength": "463", "topAac": "P 11.4%; L 8.9%; S 8.4%; A 8.2%; G 8.0%", "topDipeptides": "PP 3.0%; AP 1.7%; DL 1.5%; GA 1.5%; PE 1.5%", "classifierProbIncreasing": 0.755, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;synonym_exact_primary=WASH3P", "uniprotUrl": "https://www.uniprot.org/uniprotkb/C4AMC7/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "GAA": {"association": "Increases with age", "proteinAccession": "P10253", "proteinName": "Lysosomal alpha-glucosidase", "sequenceLength": "952", "topAac": "L 11.3%; P 8.5%; A 7.7%; G 7.7%; V 7.0%", "topDipeptides": "AL 1.3%; LL 1.3%; PA 1.2%; PL 1.2%; LQ 1.1%", "classifierProbIncreasing": 0.584, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P10253/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 48, "gene": "GAA", "compound": "DUVOGLUSTAT", "evidence": "Functional inhibition/activation", "total": 55.72, "geneScore": 10.66, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.606, "aiPoints": 6.06, "proofScore": 6, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.606 (6.1/10) + source claim unverified, needs manual review + gene importance 10.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL307429/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}]}, "DNA2": {"association": "Increases with age", "proteinAccession": "P51530", "proteinName": "DNA replication ATP-dependent helicase/nuclease DNA2", "sequenceLength": "1060", "topAac": "L 12.3%; S 7.9%; K 7.4%; E 7.1%; I 6.8%", "topDipeptides": "LL 1.3%; KL 1.1%; LE 1.1%; VL 1.1%; EL 1.0%", "classifierProbIncreasing": 0.26, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P51530/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 37, "gene": "DNA2", "compound": "DNA2 inhibitor C5 (4-hydroxy-8-nitroquinoline-3-carboxylic acid)", "evidence": "Functional inhibition/activation", "total": 57.33, "geneScore": 10.65, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.3681, "aiPoints": 3.68, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.368 (3.7/10) + verified source + gene importance 10.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/27211550/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "LOC650761": {"association": "Decreases with age", "proteinAccession": "", "proteinName": "", "sequenceLength": "", "topAac": "", "topDipeptides": "", "classifierProbIncreasing": null, "classifierPrediction": "", "mappingStatus": "missing_no_exact_uniprot_sequence", "uniprotUrl": "", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "IFRD1": {"association": "Decreases with age", "proteinAccession": "O00458", "proteinName": "Interferon-related developmental regulator 1", "sequenceLength": "451", "topAac": "L 10.4%; A 8.9%; E 8.0%; K 8.0%; S 7.5%", "topDipeptides": "AA 2.4%; AT 1.3%; KK 1.3%; LA 1.3%; LE 1.3%", "classifierProbIncreasing": 0.526, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/O00458/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 1, "gene": "IFRD1", "compound": "Oridonin", "evidence": "Functional inhibition/activation", "total": 82.38, "geneScore": 10.98, "evidenceScore": 28, "lifespanScore": 20, "aiChemicalScore": 0.8401, "aiPoints": 8.4, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + compound lifespan/healthspan evidence in model organisms (20/20) + AI chemical score 0.840 (8.4/10) + verified source + gene importance 11.0/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://visualize.jove.com/29091322-a-novel-diterpenoid-suppresses-osteoclastogenesis-and-promotes-osteogenesis-by-inhibiting-ifrd1-mediated-and-iκbα-mediated-p65-nuclear-translocation", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "CEP164": {"association": "Increases with age", "proteinAccession": "Q9UPV0", "proteinName": "Centrosomal protein of 164 kDa", "sequenceLength": "1460", "topAac": "E 13.6%; L 12.2%; S 10.8%; Q 8.1%; A 7.7%", "topDipeptides": "EE 2.7%; SL 2.1%; LE 2.0%; SS 1.9%; LS 1.6%", "classifierProbIncreasing": 0.868, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9UPV0/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "EIF4G2": {"association": "Decreases with age", "proteinAccession": "P78344", "proteinName": "Eukaryotic translation initiation factor 4 gamma 2", "sequenceLength": "907", "topAac": "L 12.5%; K 8.0%; E 7.9%; S 7.1%; Q 6.8%", "topDipeptides": "LL 1.7%; EE 1.3%; FL 1.3%; KL 1.3%; LE 1.3%", "classifierProbIncreasing": 0.742, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P78344/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 82, "gene": "EIF4G2", "compound": "4-aminobiphenyl (4-ABP)", "evidence": "Computational prediction", "total": 42.67, "geneScore": 10.68, "evidenceScore": 10, "lifespanScore": 0, "aiChemicalScore": 0.6989, "aiPoints": 6.99, "proofScore": 10, "proteinScore": 5, "reason": "Computational prediction evidence (10/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.699 (7.0/10) + verified source + gene importance 10.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/41186865/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "TCEA1": {"association": "Decreases with age", "proteinAccession": "P23193", "proteinName": "Transcription elongation factor A protein 1", "sequenceLength": "301", "topAac": "K 10.6%; E 9.3%; A 7.6%; L 7.6%; S 7.6%", "topDipeptides": "DE 2.3%; KK 2.3%; KN 2.3%; EE 2.0%; AI 1.7%", "classifierProbIncreasing": 0.123, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P23193/entry", "compoundStatus": "only unnamed ChEMBL row(s) in V3; no named compound to score, name not invented", "compounds": []}, "CC2D1B": {"association": "Increases with age", "proteinAccession": "Q5T0F9", "proteinName": "Coiled-coil and C2 domain-containing protein 1B", "sequenceLength": "858", "topAac": "A 11.7%; E 11.1%; L 10.1%; P 9.1%; R 6.8%", "topDipeptides": "LE 2.1%; EE 1.6%; AP 1.5%; PP 1.5%; AA 1.4%", "classifierProbIncreasing": 0.793, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q5T0F9/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "SRP54": {"association": "Decreases with age", "proteinAccession": "P61011", "proteinName": "Signal recognition particle subunit SRP54", "sequenceLength": "504", "topAac": "K 9.5%; G 8.7%; A 7.9%; L 7.9%; M 6.5%", "topDipeptides": "KL 1.8%; KG 1.4%; AK 1.0%; FK 1.0%; GG 1.0%", "classifierProbIncreasing": 0.077, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P61011/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 12, "gene": "SRP54", "compound": "TAS-103 (Takeda103A; BMS-247615)", "evidence": "Direct binding", "total": 65.77, "geneScore": 10.66, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.7107, "aiPoints": 7.11, "proofScore": 8, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.711 (7.1/10) + verified source + gene importance 10.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://molpharm.aspetjournals.org/article/S0026-895X(24)04791-6/abstract", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "CLCF1": {"association": "Increases with age", "proteinAccession": "Q9UBD9", "proteinName": "Cardiotrophin-like cytokine factor 1", "sequenceLength": "225", "topAac": "L 16.9%; A 9.3%; P 8.9%; G 7.6%; T 6.7%", "topDipeptides": "LG 2.2%; LR 2.2%; AA 1.8%; DF 1.8%; GP 1.8%", "classifierProbIncreasing": 0.767, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9UBD9/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 57, "gene": "CLCF1", "compound": "Anti-CLCF1 monoclonal antibody (unnamed in abstract)", "evidence": "Functional inhibition/activation", "total": 53.57, "geneScore": 10.57, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 10.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC4569535/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "NBPF9": {"association": "Increases with age", "proteinAccession": "P0DPF3", "proteinName": "NBPF family member NBPF9", "sequenceLength": "1111", "topAac": "E 14.6%; L 10.8%; S 8.8%; Q 7.2%; K 6.9%", "topDipeptides": "EE 3.2%; EK 2.0%; LE 1.6%; EV 1.4%; LA 1.4%", "classifierProbIncreasing": 0.686, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P0DPF3/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "TBC1D23": {"association": "Decreases with age", "proteinAccession": "Q9NUY8", "proteinName": "TBC1 domain family member 23", "sequenceLength": "699", "topAac": "L 10.3%; S 10.2%; E 7.2%; I 6.7%; D 6.6%", "topDipeptides": "HL 1.3%; SS 1.3%; AL 1.1%; DL 1.1%; LQ 1.1%", "classifierProbIncreasing": 0.198, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9NUY8/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "PPM1A": {"association": "Decreases with age", "proteinAccession": "P35813", "proteinName": "Protein phosphatase 1A", "sequenceLength": "382", "topAac": "E 8.4%; G 8.4%; V 8.1%; D 7.3%; L 7.3%", "topDipeptides": "AV 1.6%; GS 1.6%; LE 1.6%; GL 1.3%; DD 1.0%", "classifierProbIncreasing": 0.083, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P35813/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 3, "gene": "PPM1A", "compound": "Sanguinarine", "evidence": "Functional inhibition/activation", "total": 79.75, "geneScore": 10.52, "evidenceScore": 28, "lifespanScore": 20, "aiChemicalScore": 0.6231, "aiPoints": 6.23, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + compound lifespan/healthspan evidence in model organisms (20/20) + AI chemical score 0.623 (6.2/10) + verified source + gene importance 10.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/28176854/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 24, "gene": "PPM1A", "compound": "SMIP-30", "evidence": "Functional inhibition/activation", "total": 59.97, "geneScore": 10.52, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.645, "aiPoints": 6.45, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.645 (6.5/10) + verified source + gene importance 10.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9764063/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 59, "gene": "PPM1A", "compound": "SMIP-031", "evidence": "Functional inhibition/activation", "total": 53.4, "geneScore": 10.52, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.5888, "aiPoints": 5.89, "proofScore": 4, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.589 (5.9/10) + source claim unverified, needs manual review + gene importance 10.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://accounts.public.ce.basespace.illumina.com/b/search/article.nb?id=38958057", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}]}, "P2RX7": {"association": "Increases with age", "proteinAccession": "Q99572", "proteinName": "P2X purinoceptor 7", "sequenceLength": "595", "topAac": "L 8.1%; S 6.9%; V 6.6%; R 6.4%; K 6.1%", "topDipeptides": "LL 1.0%; RK 1.0%; CC 0.8%; FR 0.8%; GI 0.8%", "classifierProbIncreasing": 0.597, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q99572/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 7, "gene": "P2RX7", "compound": "A-740003", "evidence": "Functional inhibition/activation", "total": 68.85, "geneScore": 10.26, "evidenceScore": 28, "lifespanScore": 10, "aiChemicalScore": 0.5593, "aiPoints": 5.59, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + senescence/healthspan-related evidence (not lifespan proof) (10/20) + AI chemical score 0.559 (5.6/10) + verified source + gene in v3 SHAP top-100 (mean |SHAP| 0.101) + gene importance 10.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/16982702/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 9, "gene": "P2RX7", "compound": "A-804598", "evidence": "Direct binding", "total": 66.97, "geneScore": 10.26, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.6712, "aiPoints": 6.71, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.671 (6.7/10) + verified source + gene in v3 SHAP top-100 (mean |SHAP| 0.101) + gene importance 10.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://hero.epa.gov/reference/558693/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 11, "gene": "P2RX7", "compound": "AZ10606120", "evidence": "Direct binding", "total": 66.18, "geneScore": 10.26, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.5916, "aiPoints": 5.92, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.592 (5.9/10) + verified source + gene in v3 SHAP top-100 (mean |SHAP| 0.101) + gene importance 10.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/28389651/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 43, "gene": "P2RX7", "compound": "AZD9056", "evidence": "Functional inhibition/activation", "total": 56.25, "geneScore": 10.26, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.4993, "aiPoints": 4.99, "proofScore": 8, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.499 (5.0/10) + verified source + gene in v3 SHAP top-100 (mean |SHAP| 0.101) + gene importance 10.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://conductscience.org/library/genes/5027", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 52, "gene": "P2RX7", "compound": "JNJ-54175446", "evidence": "Functional inhibition/activation", "total": 55.1, "geneScore": 10.26, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.3843, "aiPoints": 3.84, "proofScore": 8, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.384 (3.8/10) + verified source + gene in v3 SHAP top-100 (mean |SHAP| 0.101) + gene importance 10.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://conductscience.org/library/genes/5027", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "KCMF1": {"association": "Decreases with age", "proteinAccession": "Q9P0J7", "proteinName": "E3 ubiquitin-protein ligase KCMF1", "sequenceLength": "381", "topAac": "S 11.8%; L 9.2%; T 8.4%; R 7.6%; E 7.3%", "topDipeptides": "SS 3.2%; QL 1.8%; ES 1.6%; TT 1.6%; GG 1.3%", "classifierProbIncreasing": 0.074, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9P0J7/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 6, "gene": "KCMF1", "compound": "Rhoifolin", "evidence": "Direct binding", "total": 73.12, "geneScore": 9.37, "evidenceScore": 35, "lifespanScore": 10, "aiChemicalScore": 0.7745, "aiPoints": 7.74, "proofScore": 6, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + senescence/healthspan-related evidence (not lifespan proof) (10/20) + AI chemical score 0.774 (7.7/10) + source claim unverified, needs manual review + gene importance 9.4/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.metabolismjournal.com/article/S0026-0495(26)00161-7/abstract", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}, {"rank": 83, "gene": "KCMF1", "compound": "Plantainoside D", "evidence": "Computational prediction", "total": 42.16, "geneScore": 9.37, "evidenceScore": 10, "lifespanScore": 0, "aiChemicalScore": 0.7785, "aiPoints": 7.79, "proofScore": 10, "proteinScore": 5, "reason": "Computational prediction evidence (10/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.778 (7.8/10) + verified source + gene importance 9.4/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/41391693/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "IL15": {"association": "Increases with age", "proteinAccession": "P40933", "proteinName": "Interleukin-15", "sequenceLength": "162", "topAac": "L 12.3%; S 11.1%; I 9.9%; E 8.6%; N 6.2%", "topDipeptides": "IS 2.5%; TE 2.5%; ES 1.9%; FL 1.9%; LE 1.9%", "classifierProbIncreasing": 0.009, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P40933/entry", "compoundStatus": "only unnamed ChEMBL row(s) in V3; no named compound to score, name not invented", "compounds": []}, "GABBR1": {"association": "Increases with age", "proteinAccession": "Q9UBS5", "proteinName": "Gamma-aminobutyric acid type B receptor subunit 1", "sequenceLength": "961", "topAac": "L 10.4%; S 7.7%; G 7.0%; V 6.5%; E 6.3%", "topDipeptides": "LL 1.5%; GG 1.2%; LA 1.1%; SS 1.1%; AV 0.9%", "classifierProbIncreasing": 0.645, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9UBS5/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 5, "gene": "GABBR1", "compound": "GABA", "evidence": "Direct binding", "total": 73.33, "geneScore": 9.31, "evidenceScore": 35, "lifespanScore": 10, "aiChemicalScore": 0.4018, "aiPoints": 4.02, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + senescence/healthspan-related evidence (not lifespan proof) (10/20) + AI chemical score 0.402 (4.0/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://rcastoragev2.blob.core.windows.net/dcab72f88642657a340f648afc362951/PMC3865065.pdf", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 13, "gene": "GABBR1", "compound": "Baclofen", "evidence": "Direct binding", "total": 65.38, "geneScore": 9.31, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.6064, "aiPoints": 6.06, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.606 (6.1/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.rcsb.org/structure/4MS4", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 14, "gene": "GABBR1", "compound": "CGP54626", "evidence": "Direct binding", "total": 65.03, "geneScore": 9.31, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.5721, "aiPoints": 5.72, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.572 (5.7/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ncbi.nlm.nih.gov/Structure/pdb/4MR7", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "FAM38A": {"association": "Increases with age", "proteinAccession": "Q92508", "proteinName": "Piezo-type mechanosensitive ion channel component 1", "sequenceLength": "2521", "topAac": "L 14.6%; A 8.1%; V 7.2%; R 7.0%; E 6.3%", "topDipeptides": "LL 2.7%; EE 1.3%; LV 1.3%; LA 1.2%; AL 1.1%", "classifierProbIncreasing": 0.841, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;synonym_exact_primary=PIEZO1;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q92508/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 39, "gene": "FAM38A", "compound": "Yoda1", "evidence": "Functional inhibition/activation", "total": 57.3, "geneScore": 9.3, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.5991, "aiPoints": 5.99, "proofScore": 10, "proteinScore": 4, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.599 (6.0/10) + verified source + gene importance 9.3/20 + verified UniProt sequence via renamed/synonym gene mapping; AAC/DPC available (4/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC4456433/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 41, "gene": "FAM38A", "compound": "Dooku1", "evidence": "Functional inhibition/activation", "total": 56.8, "geneScore": 9.3, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.5491, "aiPoints": 5.49, "proofScore": 10, "proteinScore": 4, "reason": "Functional inhibition/activation evidence (28/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.549 (5.5/10) + verified source + gene importance 9.3/20 + verified UniProt sequence via renamed/synonym gene mapping; AAC/DPC available (4/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/29498036/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 46, "gene": "FAM38A", "compound": "Jedi1", "evidence": "Functional inhibition/activation", "total": 55.82, "geneScore": 9.3, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.4512, "aiPoints": 4.51, "proofScore": 10, "proteinScore": 4, "reason": "Functional inhibition/activation evidence (28/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.451 (4.5/10) + verified source + gene importance 9.3/20 + verified UniProt sequence via renamed/synonym gene mapping; AAC/DPC available (4/5)", "proofUrl": "https://www.nature.com/articles/s41467-018-03570-9?error=cookies_not_supported&code=8ef7a837-d467-4ba2-b030-671e3a6bb228", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 49, "gene": "FAM38A", "compound": "Jedi2", "evidence": "Functional inhibition/activation", "total": 55.61, "geneScore": 9.3, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.4308, "aiPoints": 4.31, "proofScore": 10, "proteinScore": 4, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.431 (4.3/10) + verified source + gene importance 9.3/20 + verified UniProt sequence via renamed/synonym gene mapping; AAC/DPC available (4/5)", "proofUrl": "https://www.nature.com/articles/s41467-018-03570-9?error=cookies_not_supported&code=8ef7a837-d467-4ba2-b030-671e3a6bb228", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 68, "gene": "FAM38A", "compound": "GsMTx4", "evidence": "Functional inhibition/activation", "total": 51.3, "geneScore": 9.3, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 4, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 9.3/20 + verified UniProt sequence via renamed/synonym gene mapping; AAC/DPC available (4/5)", "proofUrl": "https://preview-www.nature.com/articles/s41598-026-35673-5", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "BATF3": {"association": "Increases with age", "proteinAccession": "Q9NR55", "proteinName": "Basic leucine zipper transcriptional factor ATF-like 3", "sequenceLength": "127", "topAac": "P 11.0%; E 10.2%; L 10.2%; Q 9.4%; R 9.4%", "topDipeptides": "AA 2.4%; PQ 2.4%; QP 2.4%; RR 2.4%; VA 2.4%", "classifierProbIncreasing": 0.647, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9NR55/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "ABLIM1": {"association": "Decreases with age", "proteinAccession": "O14639", "proteinName": "Actin-binding LIM protein 1", "sequenceLength": "778", "topAac": "S 9.0%; P 7.8%; R 7.6%; G 7.2%; L 6.8%", "topDipeptides": "SS 1.5%; GE 1.0%; RP 1.0%; SP 1.0%; GR 0.9%", "classifierProbIncreasing": 0.461, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/O14639/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "CRLF3": {"association": "Decreases with age", "proteinAccession": "Q8IUI8", "proteinName": "Cytokine receptor-like factor 3", "sequenceLength": "442", "topAac": "L 9.7%; E 8.6%; V 8.4%; G 7.5%; S 7.2%", "topDipeptides": "LL 1.4%; DS 1.1%; IE 1.1%; LD 1.1%; LV 1.1%", "classifierProbIncreasing": 0.686, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q8IUI8/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 62, "gene": "CRLF3", "compound": "Erythropoietin (Epo)", "evidence": "Functional inhibition/activation", "total": 52.28, "geneScore": 9.28, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pure.mpg.de/rest/items/item_3669468_2/component/file_3669474/content", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 63, "gene": "CRLF3", "compound": "EV-3 (erythropoietin splice variant lacking exon 3)", "evidence": "Functional inhibition/activation", "total": 52.28, "geneScore": 9.28, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pure.mpg.de/rest/items/item_3669468_2/component/file_3669474/content", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 64, "gene": "CRLF3", "compound": "HBSP (helix B surface peptide)", "evidence": "Functional inhibition/activation", "total": 52.28, "geneScore": 9.28, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pure.mpg.de/rest/items/item_3669468_2/component/file_3669474/content", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 65, "gene": "CRLF3", "compound": "P16 (Epo A helix-derived peptide)", "evidence": "Functional inhibition/activation", "total": 52.28, "geneScore": 9.28, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pure.mpg.de/rest/items/item_3669468_2/component/file_3669474/content", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 66, "gene": "CRLF3", "compound": "Thrombopoietin (Tpo)", "evidence": "Functional inhibition/activation", "total": 52.28, "geneScore": 9.28, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pure.mpg.de/rest/items/item_3669468_2/component/file_3669474/content", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "BAG1": {"association": "Increases with age", "proteinAccession": "Q99933", "proteinName": "BAG family molecular chaperone regulator 1", "sequenceLength": "345", "topAac": "E 13.3%; R 9.9%; L 9.3%; A 7.5%; K 7.2%", "topDipeptides": "EE 3.8%; SE 2.3%; TR 2.0%; RS 1.7%; EL 1.5%", "classifierProbIncreasing": 0.798, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q99933/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 32, "gene": "BAG1", "compound": "JG-98", "evidence": "Functional inhibition/activation", "total": 58.09, "geneScore": 9.28, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.5803, "aiPoints": 5.8, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.580 (5.8/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC4456214/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 36, "gene": "BAG1", "compound": "Thio-2", "evidence": "Functional inhibition/activation", "total": 57.42, "geneScore": 9.28, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.5134, "aiPoints": 5.13, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.513 (5.1/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://aacrjournals.org/mct/article/12/11/2400/91529/Isolation-of-a-Novel-Thioflavin-S-Derived-Compound", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 38, "gene": "BAG1", "compound": "Thioflavin S", "evidence": "Functional inhibition/activation", "total": 57.31, "geneScore": 9.28, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.5028, "aiPoints": 5.03, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.503 (5.0/10) + verified source + gene importance 9.3/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://jpet.aspetjournals.org/article/S0022-3565(24)38657-4/abstract", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "PCNXL3": {"association": "Increases with age", "proteinAccession": "Q9H6A9", "proteinName": "Pecanex-like protein 3", "sequenceLength": "2034", "topAac": "L 12.4%; S 10.1%; P 8.5%; G 8.1%; A 8.1%", "topDipeptides": "LL 2.0%; SL 1.4%; LS 1.4%; PP 1.3%; SS 1.3%", "classifierProbIncreasing": 0.762, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;synonym_exact_primary=PCNX3;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9H6A9/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "SHROOM4": {"association": "Increases with age", "proteinAccession": "Q9ULL8", "proteinName": "Protein Shroom4", "sequenceLength": "1493", "topAac": "S 12.3%; E 9.3%; L 9.0%; P 8.0%; A 6.8%", "topDipeptides": "EE 2.4%; SS 1.7%; PP 1.3%; AS 1.1%; LL 1.1%", "classifierProbIncreasing": 0.591, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9ULL8/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "CAPRIN1": {"association": "Decreases with age", "proteinAccession": "Q14444", "proteinName": "Caprin-1", "sequenceLength": "709", "topAac": "Q 11.3%; S 9.2%; P 8.3%; E 8.0%; A 6.9%", "topDipeptides": "RG 1.6%; SG 1.6%; QP 1.4%; AA 1.1%; AS 1.1%", "classifierProbIncreasing": 0.373, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q14444/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 60, "gene": "CAPRIN1", "compound": "compound 0043", "evidence": "Functional inhibition/activation", "total": 52.44, "geneScore": 9.44, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 9.4/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/42681755/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 61, "gene": "CAPRIN1", "compound": "compound 0152", "evidence": "Functional inhibition/activation", "total": 52.44, "geneScore": 9.44, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 9.4/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/42681755/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "LOC196549": {"association": "Increases with age", "proteinAccession": "", "proteinName": "", "sequenceLength": "", "topAac": "", "topDipeptides": "", "classifierProbIncreasing": null, "classifierPrediction": "", "mappingStatus": "missing_no_exact_uniprot_sequence", "uniprotUrl": "", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "GDPD5": {"association": "Increases with age", "proteinAccession": "Q8WTR4", "proteinName": "Glycerophosphodiester phosphodiesterase 2", "sequenceLength": "605", "topAac": "L 13.1%; S 8.3%; A 7.6%; V 7.3%; T 6.8%", "topDipeptides": "LL 1.3%; TL 1.3%; AV 1.2%; LA 1.2%; LS 1.2%", "classifierProbIncreasing": 0.666, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q8WTR4/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "ZNF654": {"association": "Decreases with age", "proteinAccession": "Q8IZM8", "proteinName": "Zinc finger protein 654", "sequenceLength": "1128", "topAac": "L 9.6%; E 9.2%; S 8.1%; K 6.2%; D 5.9%", "topDipeptides": "EE 1.3%; SS 1.2%; AL 1.1%; ES 0.8%; LP 0.8%", "classifierProbIncreasing": 0.367, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q8IZM8/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 73, "gene": "ZNF654", "compound": "pomalidomide", "evidence": "Screening/chemical proteomics", "total": 49.88, "geneScore": 9.25, "evidenceScore": 20, "lifespanScore": 0, "aiChemicalScore": 0.5632, "aiPoints": 5.63, "proofScore": 10, "proteinScore": 5, "reason": "Screening/chemical proteomics evidence (20/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.563 (5.6/10) + verified source + gene importance 9.2/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.science.org/doi/abs/10.1126/science.aat0572", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 74, "gene": "ZNF654", "compound": "thalidomide", "evidence": "Screening/chemical proteomics", "total": 49.66, "geneScore": 9.25, "evidenceScore": 20, "lifespanScore": 0, "aiChemicalScore": 0.5415, "aiPoints": 5.42, "proofScore": 10, "proteinScore": 5, "reason": "Screening/chemical proteomics evidence (20/35) + tested, no median-lifespan extension found (0/20) + AI chemical score 0.541 (5.4/10) + verified source + gene importance 9.2/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.science.org/doi/abs/10.1126/science.aat0572", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 75, "gene": "ZNF654", "compound": "lenalidomide", "evidence": "Screening/chemical proteomics", "total": 49.3, "geneScore": 9.25, "evidenceScore": 20, "lifespanScore": 0, "aiChemicalScore": 0.505, "aiPoints": 5.05, "proofScore": 10, "proteinScore": 5, "reason": "Screening/chemical proteomics evidence (20/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.505 (5.0/10) + verified source + gene importance 9.2/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.science.org/doi/abs/10.1126/science.aat0572", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "LOC344405": {"association": "Increases with age", "proteinAccession": "", "proteinName": "", "sequenceLength": "", "topAac": "", "topDipeptides": "", "classifierProbIncreasing": null, "classifierPrediction": "", "mappingStatus": "missing_no_exact_uniprot_sequence", "uniprotUrl": "", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "SERPINE2": {"association": "Decreases with age", "proteinAccession": "P07093", "proteinName": "Glia-derived nexin", "sequenceLength": "398", "topAac": "L 9.0%; V 8.8%; S 8.5%; I 8.0%; A 7.3%", "topDipeptides": "AS 1.3%; IV 1.3%; LP 1.3%; VL 1.3%; AV 1.0%", "classifierProbIncreasing": 0.286, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P07093/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "PHGDH": {"association": "Decreases with age", "proteinAccession": "O43175", "proteinName": "D-3-phosphoglycerate dehydrogenase", "sequenceLength": "533", "topAac": "L 12.2%; A 10.1%; G 9.4%; V 8.3%; T 6.6%", "topDipeptides": "LL 2.1%; GL 1.9%; EA 1.5%; AG 1.3%; AL 1.3%", "classifierProbIncreasing": 0.714, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/O43175/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 55, "gene": "PHGDH", "compound": "BI-4924", "evidence": "Functional inhibition/activation", "total": 54.49, "geneScore": 9.21, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.6282, "aiPoints": 6.28, "proofScore": 6, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.628 (6.3/10) + source claim unverified, needs manual review + gene importance 9.2/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL4520837/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}]}, "MYCBPAP": {"association": "Increases with age", "proteinAccession": "Q8TBZ2", "proteinName": "MYCBP-associated protein", "sequenceLength": "984", "topAac": "L 10.8%; E 9.0%; K 7.6%; R 7.4%; P 7.0%", "topDipeptides": "ED 1.1%; EE 1.1%; KE 1.1%; KK 1.0%; LL 1.0%", "classifierProbIncreasing": 0.65, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q8TBZ2/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "LOC647389": {"association": "Increases with age", "proteinAccession": "", "proteinName": "", "sequenceLength": "", "topAac": "", "topDipeptides": "", "classifierProbIncreasing": null, "classifierPrediction": "", "mappingStatus": "missing_no_exact_uniprot_sequence", "uniprotUrl": "", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "GHITM": {"association": "Decreases with age", "proteinAccession": "Q9H3K2", "proteinName": "Growth hormone-inducible transmembrane protein", "sequenceLength": "345", "topAac": "L 11.3%; G 10.4%; A 10.1%; V 8.1%; S 7.0%", "topDipeptides": "GL 2.3%; GA 2.0%; LG 1.7%; VA 1.7%; AA 1.5%", "classifierProbIncreasing": 0.537, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9H3K2/entry", "compoundStatus": "only unnamed ChEMBL row(s) in V3; no named compound to score, name not invented", "compounds": []}, "UBXN11": {"association": "Increases with age", "proteinAccession": "Q5T124", "proteinName": "UBX domain-containing protein 11", "sequenceLength": "520", "topAac": "P 11.5%; L 10.4%; G 7.7%; E 7.5%; S 7.3%", "topDipeptides": "PG 3.1%; GP 2.5%; PS 1.7%; SE 1.5%; SP 1.5%", "classifierProbIncreasing": 0.637, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q5T124/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "MEIS3P1": {"association": "Decreases with age", "proteinAccession": "A6NDR6", "proteinName": "Putative homeobox protein Meis3-like 1", "sequenceLength": "274", "topAac": "G 9.9%; S 9.9%; D 7.3%; E 7.3%; L 7.3%", "topDipeptides": "ED 2.6%; GG 1.8%; SS 1.8%; AS 1.5%; DQ 1.5%", "classifierProbIncreasing": 0.292, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact", "uniprotUrl": "https://www.uniprot.org/uniprotkb/A6NDR6/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "LOC441087": {"association": "Increases with age", "proteinAccession": "", "proteinName": "", "sequenceLength": "", "topAac": "", "topDipeptides": "", "classifierProbIncreasing": null, "classifierPrediction": "", "mappingStatus": "missing_no_exact_uniprot_sequence", "uniprotUrl": "", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "RCN2": {"association": "Decreases with age", "proteinAccession": "Q14257", "proteinName": "Reticulocalbin-2", "sequenceLength": "317", "topAac": "E 13.2%; D 12.0%; L 11.4%; A 6.6%; K 5.7%", "topDipeptides": "EE 3.5%; DY 1.9%; LG 1.9%; AL 1.6%; DE 1.6%", "classifierProbIncreasing": 0.624, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q14257/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "DRD3": {"association": "Increases with age", "proteinAccession": "P35462", "proteinName": "Dopamine receptor D3", "sequenceLength": "400", "topAac": "L 12.2%; V 10.2%; S 8.0%; A 7.5%; T 7.5%", "topDipeptides": "LS 2.3%; AL 1.5%; LK 1.5%; VL 1.5%; AV 1.3%", "classifierProbIncreasing": 0.559, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P35462/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 2, "gene": "DRD3", "compound": "HALOPERIDOL", "evidence": "Direct binding", "total": 82.04, "geneScore": 9.06, "evidenceScore": 35, "lifespanScore": 20, "aiChemicalScore": 0.6977, "aiPoints": 6.98, "proofScore": 6, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + compound lifespan/healthspan evidence in model organisms (20/20) + AI chemical score 0.698 (7.0/10) + source claim unverified, needs manual review + gene importance 9.1/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL54/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}, {"rank": 17, "gene": "DRD3", "compound": "NAXAGOLIDE", "evidence": "Direct binding", "total": 61.74, "geneScore": 9.06, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.6675, "aiPoints": 6.67, "proofScore": 6, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.667 (6.7/10) + source claim unverified, needs manual review + gene importance 9.1/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL69271/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}, {"rank": 22, "gene": "DRD3", "compound": "BP-897", "evidence": "Direct binding", "total": 61.18, "geneScore": 9.06, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.6119, "aiPoints": 6.12, "proofScore": 6, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.612 (6.1/10) + source claim unverified, needs manual review + gene importance 9.1/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL25236/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}, {"rank": 23, "gene": "DRD3", "compound": "ARIPIPRAZOLE", "evidence": "Direct binding", "total": 60.68, "geneScore": 9.06, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.5617, "aiPoints": 5.62, "proofScore": 6, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.562 (5.6/10) + source claim unverified, needs manual review + gene importance 9.1/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL1112/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}, {"rank": 25, "gene": "DRD3", "compound": "PRAMIPEXOLE", "evidence": "Direct binding", "total": 59.79, "geneScore": 9.06, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.4728, "aiPoints": 4.73, "proofScore": 6, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.473 (4.7/10) + source claim unverified, needs manual review + gene importance 9.1/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL301265/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}]}, "LRRN3": {"association": "Decreases with age", "proteinAccession": "Q9H3W5", "proteinName": "Leucine-rich repeat neuronal protein 3", "sequenceLength": "708", "topAac": "L 13.4%; N 9.0%; I 8.2%; S 7.3%; K 6.2%", "topDipeptides": "NL 2.3%; GL 1.3%; IN 1.3%; LL 1.3%; LP 1.3%", "classifierProbIncreasing": 0.192, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9H3W5/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "KBTBD7": {"association": "Decreases with age", "proteinAccession": "Q8WVZ9", "proteinName": "Kelch repeat and BTB domain-containing protein 7", "sequenceLength": "684", "topAac": "S 9.9%; L 9.8%; A 7.7%; V 7.0%; D 6.4%", "topDipeptides": "SS 1.8%; AA 1.3%; LA 1.3%; LL 1.3%; RL 1.2%", "classifierProbIncreasing": 0.395, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q8WVZ9/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "ANO9": {"association": "Increases with age", "proteinAccession": "A1A5B4", "proteinName": "Anoctamin-9", "sequenceLength": "782", "topAac": "L 11.3%; V 8.1%; R 7.2%; A 6.6%; E 6.5%", "topDipeptides": "LV 1.3%; AL 1.2%; FS 1.0%; LA 1.0%; LR 1.0%", "classifierProbIncreasing": 0.758, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/A1A5B4/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 29, "gene": "ANO9", "compound": "FLUNISOLIDE", "evidence": "Functional inhibition/activation", "total": 58.52, "geneScore": 9.03, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.6483, "aiPoints": 6.48, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.648 (6.5/10) + verified source + gene importance 9.0/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://link.springer.com/article/10.1007/s00018-026-06149-6", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "TRIM13": {"association": "Increases with age", "proteinAccession": "O60858", "proteinName": "E3 ubiquitin-protein ligase TRIM13", "sequenceLength": "407", "topAac": "L 12.3%; K 8.6%; F 7.6%; E 7.4%; S 6.9%", "topDipeptides": "SL 2.0%; KL 1.7%; LL 1.5%; ET 1.2%; LE 1.2%", "classifierProbIncreasing": 0.674, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/O60858/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "C3orf34": {"association": "Increases with age", "proteinAccession": "Q96LK0", "proteinName": "Centrosomal protein of 19 kDa", "sequenceLength": "163", "topAac": "E 10.4%; K 9.8%; L 8.6%; D 8.0%; Q 7.4%", "topDipeptides": "DD 1.9%; EQ 1.9%; FS 1.9%; KK 1.9%; QL 1.9%", "classifierProbIncreasing": 0.221, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;synonym_exact_primary=CEP19;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q96LK0/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "CISH": {"association": "Increases with age", "proteinAccession": "Q9NSE2", "proteinName": "Cytokine-inducible SH2-containing protein", "sequenceLength": "258", "topAac": "L 12.4%; P 12.4%; A 8.9%; S 8.1%; R 7.8%", "topDipeptides": "PA 2.7%; LP 2.3%; LV 1.9%; AD 1.6%; AP 1.6%", "classifierProbIncreasing": 0.859, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9NSE2/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 8, "gene": "CISH", "compound": "MN551", "evidence": "Direct binding", "total": 67.26, "geneScore": 8.96, "evidenceScore": 35, "lifespanScore": 4, "aiChemicalScore": 0.4304, "aiPoints": 4.3, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + gene-level aging context only (not a compound lifespan effect) (4/20) + AI chemical score 0.430 (4.3/10) + verified source + gene importance 9.0/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10564737/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "TDP1": {"association": "Increases with age", "proteinAccession": "Q9NUW8", "proteinName": "Tyrosyl-DNA phosphodiesterase 1", "sequenceLength": "608", "topAac": "S 10.5%; L 8.7%; K 8.6%; P 7.1%; A 6.6%", "topDipeptides": "SS 1.5%; GS 1.2%; ES 1.0%; KP 1.0%; PS 1.0%", "classifierProbIncreasing": 0.422, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9NUW8/entry", "compoundStatus": "website-only gene outside 95-gene compound scope; not scored in final ranking", "compounds": []}, "G3BP1": {"association": "Decreases with age", "proteinAccession": "Q13283", "proteinName": "Ras GTPase-activating protein-binding protein 1", "sequenceLength": "466", "topAac": "P 10.5%; E 10.3%; V 9.4%; G 8.4%; R 7.9%", "topDipeptides": "EP 2.4%; PE 2.4%; EE 2.2%; GG 1.7%; RG 1.5%", "classifierProbIncreasing": 0.772, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q13283/entry", "compoundStatus": "website-only gene outside 95-gene compound scope; not scored in final ranking", "compounds": []}, "TSGA14": {"association": "Decreases with age", "proteinAccession": "Q9BYV8", "proteinName": "Centrosomal protein of 41 kDa", "sequenceLength": "373", "topAac": "S 9.4%; L 9.1%; P 8.0%; K 7.5%; G 7.2%", "topDipeptides": "AS 1.3%; LE 1.3%; NP 1.3%; RL 1.3%; AE 1.1%", "classifierProbIncreasing": 0.482, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;synonym_exact_primary=CEP41;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9BYV8/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "MYO3B": {"association": "Increases with age", "proteinAccession": "Q8WXR4", "proteinName": "Myosin-IIIb", "sequenceLength": "1341", "topAac": "L 9.8%; S 7.3%; A 6.5%; E 6.4%; V 6.3%", "topDipeptides": "LL 1.2%; LQ 1.0%; SS 1.0%; VL 1.0%; IL 0.9%", "classifierProbIncreasing": 0.225, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q8WXR4/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 15, "gene": "MYO3B", "compound": "AST-487", "evidence": "Direct binding", "total": 64.8, "geneScore": 8.88, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.5914, "aiPoints": 5.91, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.591 (5.9/10) + verified source + gene importance 8.9/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "http://www.kinasenet.ca/showProtein?query=MYO3B", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 16, "gene": "MYO3B", "compound": "NVP-TAE684", "evidence": "Direct binding", "total": 64.35, "geneScore": 8.88, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.5464, "aiPoints": 5.46, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.546 (5.5/10) + verified source + gene importance 8.9/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "http://www.kinasenet.ca/showProtein?query=MYO3B", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 30, "gene": "MYO3B", "compound": "K-252a", "evidence": "Functional inhibition/activation", "total": 58.45, "geneScore": 8.88, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.6563, "aiPoints": 6.56, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.656 (6.6/10) + verified source + gene importance 8.9/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "http://www.kinasenet.ca/showProtein?query=MYO3B", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "TNRC6C": {"association": "Decreases with age", "proteinAccession": "Q9HCJ0", "proteinName": "Trinucleotide repeat-containing gene 6C protein", "sequenceLength": "1936", "topAac": "S 14.3%; G 11.3%; P 9.3%; A 7.8%; N 7.3%", "topDipeptides": "SS 2.6%; SG 1.9%; PP 1.6%; PS 1.5%; WG 1.4%", "classifierProbIncreasing": 0.244, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9HCJ0/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "TMEM17": {"association": "Increases with age", "proteinAccession": "Q86X19", "proteinName": "Transmembrane protein 17", "sequenceLength": "198", "topAac": "L 17.2%; I 7.6%; F 7.1%; S 6.6%; E 6.1%", "topDipeptides": "LA 2.0%; LL 2.0%; LP 2.0%; LQ 2.0%; FL 1.5%", "classifierProbIncreasing": 0.461, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q86X19/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "LOC652184": {"association": "Decreases with age", "proteinAccession": "", "proteinName": "", "sequenceLength": "", "topAac": "", "topDipeptides": "", "classifierProbIncreasing": null, "classifierPrediction": "", "mappingStatus": "missing_no_exact_uniprot_sequence", "uniprotUrl": "", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "DLST": {"association": "Increases with age", "proteinAccession": "P36957", "proteinName": "Dihydrolipoyllysine-residue succinyltransferase component of 2-oxoglutarate dehydrogenase complex, mitochondrial", "sequenceLength": "453", "topAac": "A 11.3%; V 9.9%; P 8.6%; G 6.8%; L 6.6%", "topDipeptides": "AA 1.8%; AV 1.8%; AF 1.3%; EA 1.3%; KA 1.3%", "classifierProbIncreasing": 0.293, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P36957/entry", "compoundStatus": "only unnamed ChEMBL row(s) in V3; no named compound to score, name not invented", "compounds": []}, "LOC730996": {"association": "Decreases with age", "proteinAccession": "", "proteinName": "", "sequenceLength": "", "topAac": "", "topDipeptides": "", "classifierProbIncreasing": null, "classifierPrediction": "", "mappingStatus": "missing_no_exact_uniprot_sequence", "uniprotUrl": "", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "LMBR1": {"association": "Decreases with age", "proteinAccession": "Q8WVP7", "proteinName": "Limb region 1 protein homolog", "sequenceLength": "490", "topAac": "L 17.6%; S 8.4%; I 7.1%; V 6.9%; E 6.3%", "topDipeptides": "LL 3.9%; IL 1.6%; LE 1.6%; AL 1.4%; LS 1.4%", "classifierProbIncreasing": 0.926, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q8WVP7/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "PRPF6": {"association": "Decreases with age", "proteinAccession": "O94906", "proteinName": "Pre-mRNA-processing factor 6", "sequenceLength": "941", "topAac": "A 10.5%; E 9.4%; L 9.1%; R 8.1%; K 7.5%", "topDipeptides": "AR 2.1%; EE 1.7%; LE 1.7%; RA 1.6%; RL 1.2%", "classifierProbIncreasing": 0.8, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/O94906/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 58, "gene": "PRPF6", "compound": "MOLIBRESIB", "evidence": "Screening/chemical proteomics", "total": 53.42, "geneScore": 8.85, "evidenceScore": 20, "lifespanScore": 4, "aiChemicalScore": 0.557, "aiPoints": 5.57, "proofScore": 10, "proteinScore": 5, "reason": "Screening/chemical proteomics evidence (20/35) + gene-level aging context only (not a compound lifespan effect) (4/20) + AI chemical score 0.557 (5.6/10) + verified source + gene importance 8.9/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL1232461/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "MTMR11": {"association": "Increases with age", "proteinAccession": "A4FU01", "proteinName": "Myotubularin-related protein 11", "sequenceLength": "709", "topAac": "L 12.8%; S 8.7%; P 8.2%; R 8.0%; G 7.9%", "topDipeptides": "LL 1.7%; LR 1.4%; LS 1.4%; LP 1.3%; PG 1.3%", "classifierProbIncreasing": 0.931, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/A4FU01/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "MKRN2": {"association": "Decreases with age", "proteinAccession": "Q9H000", "proteinName": "E3 ubiquitin-protein ligase makorin-2", "sequenceLength": "416", "topAac": "S 9.9%; E 8.2%; A 6.5%; K 6.2%; P 6.2%", "topDipeptides": "PS 1.7%; CR 1.4%; AS 1.2%; EK 1.2%; LS 1.2%", "classifierProbIncreasing": 0.537, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9H000/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 27, "gene": "MKRN2", "compound": "2,6-didehydroxyspeperomin B (DPB)", "evidence": "Direct binding", "total": 58.84, "geneScore": 8.84, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + aging evidence not assessed in V2 (search pending) (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 8.8/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://affinage.wi.mit.edu/gene/MKRN2", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "ERBB2IP": {"association": "Decreases with age", "proteinAccession": "Q96RT1", "proteinName": "Erbin", "sequenceLength": "1412", "topAac": "S 10.8%; L 9.7%; E 7.9%; N 6.9%; P 6.9%", "topDipeptides": "SS 1.3%; EE 1.2%; SL 1.1%; LK 1.1%; LP 1.1%", "classifierProbIncreasing": 0.112, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;synonym_exact_primary=ERBIN;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q96RT1/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "LGALS1": {"association": "Increases with age", "proteinAccession": "P09382", "proteinName": "Galectin-1", "sequenceLength": "135", "topAac": "A 10.4%; N 9.6%; L 8.9%; G 8.1%; F 7.4%", "topDipeptides": "NL 4.5%; VA 3.0%; DG 2.2%; LN 2.2%; AN 1.5%", "classifierProbIncreasing": 0.121, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P09382/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 28, "gene": "LGALS1", "compound": "OLITIGALTIN", "evidence": "Direct binding", "total": 58.79, "geneScore": 9.14, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": 0.3645, "aiPoints": 3.65, "proofScore": 6, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.364 (3.6/10) + source claim unverified, needs manual review + gene in v3 SHAP top-100 (mean |SHAP| 0.034) + gene importance 9.1/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL4297442/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}]}, "SON": {"association": "Decreases with age", "proteinAccession": "P18583", "proteinName": "Protein SON", "sequenceLength": "2426", "topAac": "S 13.9%; P 9.9%; E 9.1%; A 7.8%; L 7.7%", "topDipeptides": "RS 2.3%; SS 1.7%; SR 1.5%; EP 1.4%; LP 1.4%", "classifierProbIncreasing": 0.233, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P18583/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "LOC391157": {"association": "Decreases with age", "proteinAccession": "", "proteinName": "", "sequenceLength": "", "topAac": "", "topDipeptides": "", "classifierProbIncreasing": null, "classifierPrediction": "", "mappingStatus": "missing_no_exact_uniprot_sequence", "uniprotUrl": "", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "MGC52000": {"association": "Increases with age", "proteinAccession": "", "proteinName": "", "sequenceLength": "", "topAac": "", "topDipeptides": "", "classifierProbIncreasing": null, "classifierPrediction": "", "mappingStatus": "missing_no_exact_uniprot_sequence", "uniprotUrl": "", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "FAM39E": {"association": "Increases with age", "proteinAccession": "A8K0Z3", "proteinName": "WASH complex subunit 1", "sequenceLength": "465", "topAac": "P 11.4%; L 8.8%; S 8.6%; A 8.2%; G 8.0%", "topDipeptides": "PP 3.0%; AP 1.7%; DL 1.5%; GA 1.5%; PG 1.5%", "classifierProbIncreasing": 0.798, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;synonym_exact_primary=WASHC1;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/A8K0Z3/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "ADCK1": {"association": "Increases with age", "proteinAccession": "Q86TW2", "proteinName": "AarF domain-containing protein kinase 1", "sequenceLength": "530", "topAac": "L 13.8%; A 7.5%; V 7.0%; S 6.8%; R 6.6%", "topDipeptides": "VL 1.5%; LA 1.3%; LL 1.3%; AL 1.1%; AV 1.1%", "classifierProbIncreasing": 0.555, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q86TW2/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 45, "gene": "ADCK1", "compound": "R-406", "evidence": "Screening/chemical proteomics", "total": 55.84, "geneScore": 8.74, "evidenceScore": 20, "lifespanScore": 10, "aiChemicalScore": 0.6102, "aiPoints": 6.1, "proofScore": 6, "proteinScore": 5, "reason": "Screening/chemical proteomics evidence (20/35) + senescence/healthspan-related evidence (not lifespan proof) (10/20) + AI chemical score 0.610 (6.1/10) + source claim unverified, needs manual review + gene importance 8.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL475251/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}, {"rank": 79, "gene": "ADCK1", "compound": "PACRITINIB", "evidence": "Screening/chemical proteomics", "total": 45.36, "geneScore": 8.74, "evidenceScore": 20, "lifespanScore": 0, "aiChemicalScore": 0.5621, "aiPoints": 5.62, "proofScore": 6, "proteinScore": 5, "reason": "Screening/chemical proteomics evidence (20/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.562 (5.6/10) + source claim unverified, needs manual review + gene importance 8.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL2035187/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}, {"rank": 80, "gene": "ADCK1", "compound": "ABEMACICLIB", "evidence": "Screening/chemical proteomics", "total": 44.85, "geneScore": 8.74, "evidenceScore": 20, "lifespanScore": 0, "aiChemicalScore": 0.5109, "aiPoints": 5.11, "proofScore": 6, "proteinScore": 5, "reason": "Screening/chemical proteomics evidence (20/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.511 (5.1/10) + source claim unverified, needs manual review + gene importance 8.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL3301610/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}, {"rank": 81, "gene": "ADCK1", "compound": "ZOTIRACICLIB", "evidence": "Screening/chemical proteomics", "total": 44.66, "geneScore": 8.74, "evidenceScore": 20, "lifespanScore": 0, "aiChemicalScore": 0.4924, "aiPoints": 4.92, "proofScore": 6, "proteinScore": 5, "reason": "Screening/chemical proteomics evidence (20/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.492 (4.9/10) + source claim unverified, needs manual review + gene importance 8.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL1944698/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "source_claim_unverified"}]}, "C6orf59": {"association": "Increases with age", "proteinAccession": "Q9H0P7", "proteinName": "Putative uncharacterized protein encoded by AGPAT4-IT1", "sequenceLength": "198", "topAac": "L 11.6%; G 10.1%; A 9.6%; S 9.6%; P 7.6%", "topDipeptides": "LL 2.5%; CL 2.0%; LC 2.0%; SA 2.0%; CA 1.5%", "classifierProbIncreasing": 0.197, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;synonym_exact_primary=AGPAT4-IT1", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9H0P7/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "YME1L1": {"association": "Decreases with age", "proteinAccession": "Q96TA2", "proteinName": "ATP-dependent zinc metalloprotease YME1L1", "sequenceLength": "773", "topAac": "L 10.1%; S 7.8%; K 7.4%; E 7.0%; G 6.6%", "topDipeptides": "LL 1.6%; GK 1.2%; KN 1.0%; LK 1.0%; PE 1.0%", "classifierProbIncreasing": 0.448, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q96TA2/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 77, "gene": "YME1L1", "compound": "lycorine", "evidence": "Computational prediction", "total": 48.42, "geneScore": 8.71, "evidenceScore": 10, "lifespanScore": 10, "aiChemicalScore": 0.4705, "aiPoints": 4.71, "proofScore": 10, "proteinScore": 5, "reason": "Computational prediction evidence (10/35) + senescence/healthspan-related evidence (not lifespan proof) (10/20) + AI chemical score 0.470 (4.7/10) + verified source + gene importance 8.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://eurekamag.com/research/105/194/105194500.php", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 84, "gene": "YME1L1", "compound": "cisplatin", "evidence": "Indirect association", "total": 35.98, "geneScore": 8.71, "evidenceScore": 5, "lifespanScore": 4, "aiChemicalScore": 0.327, "aiPoints": 3.27, "proofScore": 10, "proteinScore": 5, "reason": "Indirect association evidence (5/35) + gene-level aging context only (not a compound lifespan effect) (4/20) + AI chemical score 0.327 (3.3/10) + verified source + gene importance 8.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ncbi.nlm.nih.gov/pubmed/39680752/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "CMTM1": {"association": "Increases with age", "proteinAccession": "Q8IZ96", "proteinName": "CKLF-like MARVEL transmembrane domain-containing protein 1", "sequenceLength": "169", "topAac": "L 14.2%; A 10.1%; I 8.3%; T 7.7%; V 7.7%", "topDipeptides": "IT 2.4%; LT 2.4%; PE 2.4%; DA 1.8%; FI 1.8%", "classifierProbIncreasing": 0.488, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q8IZ96/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "MTCH1": {"association": "Increases with age", "proteinAccession": "Q9NZJ7", "proteinName": "Mitochondrial carrier homolog 1", "sequenceLength": "389", "topAac": "G 11.6%; L 10.8%; A 9.5%; S 8.2%; V 8.2%", "topDipeptides": "AG 2.1%; GA 2.1%; GL 2.1%; LG 1.8%; LL 1.8%", "classifierProbIncreasing": 0.444, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9NZJ7/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 85, "gene": "MTCH1", "compound": "Avenanthramide C + doxorubicin (combination)", "evidence": "Indirect association", "total": 31.64, "geneScore": 7.64, "evidenceScore": 5, "lifespanScore": 4, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Indirect association evidence (5/35) + gene-level aging context only (not a compound lifespan effect) (4/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11877058/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "PTPN22": {"association": "Decreases with age", "proteinAccession": "Q9Y2R2", "proteinName": "Tyrosine-protein phosphatase non-receptor type 22", "sequenceLength": "807", "topAac": "S 12.8%; K 8.4%; L 7.7%; E 7.3%; P 7.2%", "topDipeptides": "SS 2.1%; SL 1.9%; KS 1.2%; SK 1.2%; TS 1.2%", "classifierProbIncreasing": 0.417, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9Y2R2/entry", "compoundStatus": "website-only gene outside 95-gene compound scope; not scored in final ranking", "compounds": []}, "SLC16A10": {"association": "Decreases with age", "proteinAccession": "Q8TF71", "proteinName": "Monocarboxylate transporter 10", "sequenceLength": "515", "topAac": "L 10.5%; G 10.1%; V 8.9%; S 8.7%; F 7.8%", "topDipeptides": "VG 1.8%; LF 1.6%; SS 1.6%; VL 1.6%; AV 1.4%", "classifierProbIncreasing": 0.964, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q8TF71/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 31, "gene": "SLC16A10", "compound": "3,5,3'-triiodothyronine (T3)", "evidence": "Functional inhibition/activation", "total": 58.26, "geneScore": 7.64, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.7623, "aiPoints": 7.62, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.762 (7.6/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/18337592/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 40, "gene": "SLC16A10", "compound": "bromsulphthalein (BSP)", "evidence": "Functional inhibition/activation", "total": 56.84, "geneScore": 7.64, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.6203, "aiPoints": 6.2, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.620 (6.2/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.solvobiotech.com/transporters/mct10", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 47, "gene": "SLC16A10", "compound": "L-phenylalanine", "evidence": "Functional inhibition/activation", "total": 55.74, "geneScore": 7.64, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.5101, "aiPoints": 5.1, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.510 (5.1/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/18337592/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 53, "gene": "SLC16A10", "compound": "desipramine", "evidence": "Functional inhibition/activation", "total": 54.66, "geneScore": 7.64, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.4019, "aiPoints": 4.02, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.402 (4.0/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.solvobiotech.com/transporters/mct10", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 56, "gene": "SLC16A10", "compound": "L-tryptophan", "evidence": "Functional inhibition/activation", "total": 54.05, "geneScore": 7.64, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.3406, "aiPoints": 3.41, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + aging evidence not assessed in V2 (search pending) (0/20) + AI chemical score 0.341 (3.4/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pubmed.ncbi.nlm.nih.gov/18337592/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "ZMAT3": {"association": "Increases with age", "proteinAccession": "Q9HA38", "proteinName": "Zinc finger matrin-type protein 3", "sequenceLength": "289", "topAac": "P 9.3%; A 8.7%; S 8.7%; L 7.6%; E 7.3%", "topDipeptides": "PP 2.4%; AQ 1.4%; EE 1.4%; LA 1.4%; NS 1.4%", "classifierProbIncreasing": 0.334, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9HA38/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "CD7": {"association": "Decreases with age", "proteinAccession": "P09564", "proteinName": "T-cell antigen CD7", "sequenceLength": "240", "topAac": "L 12.5%; A 10.4%; P 8.8%; S 8.8%; G 7.9%", "topDipeptides": "AL 2.9%; LL 2.5%; LP 2.5%; LA 2.1%; SA 2.1%", "classifierProbIncreasing": 0.7, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P09564/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 33, "gene": "CD7", "compound": "J87", "evidence": "Direct binding", "total": 57.66, "geneScore": 7.66, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10813019/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 69, "gene": "CD7", "compound": "huTH69-DE-vcMMAE", "evidence": "Functional inhibition/activation", "total": 50.66, "geneScore": 7.66, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://ash.confex.com/ash/2024/webprogram/Paper207737.html", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 70, "gene": "CD7", "compound": "J87-Dxd (J87-deruxtecan ADC)", "evidence": "Functional inhibition/activation", "total": 50.66, "geneScore": 7.66, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.7/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10813019/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "FCAR": {"association": "Increases with age", "proteinAccession": "P24071", "proteinName": "Immunoglobulin alpha Fc receptor", "sequenceLength": "287", "topAac": "L 11.1%; S 8.4%; A 7.0%; G 5.9%; P 5.9%", "topDipeptides": "LV 2.4%; GL 1.4%; SA 1.4%; SL 1.4%; YR 1.4%", "classifierProbIncreasing": 0.386, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P24071/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 34, "gene": "FCAR", "compound": "IgA1-Fc", "evidence": "Direct binding", "total": 57.64, "geneScore": 7.64, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.rcsb.org/structure/1OW0", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "CIC": {"association": "Increases with age", "proteinAccession": "Q96RK0", "proteinName": "Protein capicua homolog", "sequenceLength": "2517", "topAac": "P 16.5%; A 11.2%; S 10.9%; G 10.2%; L 6.6%", "topDipeptides": "PP 3.1%; AP 2.4%; PG 2.4%; PA 2.3%; PS 1.8%", "classifierProbIncreasing": 0.83, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q96RK0/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "SRRM2": {"association": "Increases with age", "proteinAccession": "Q9UQ35", "proteinName": "Serine/arginine repetitive matrix protein 2", "sequenceLength": "2752", "topAac": "S 23.3%; R 17.0%; P 12.2%; A 6.6%; T 6.2%", "topDipeptides": "RS 6.3%; SS 6.3%; SR 5.7%; SP 4.0%; RR 3.6%", "classifierProbIncreasing": 0.331, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9UQ35/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "LMF2": {"association": "Increases with age", "proteinAccession": "Q9BU23", "proteinName": "Lipase maturation factor 2", "sequenceLength": "707", "topAac": "L 16.5%; A 9.5%; P 7.4%; R 6.8%; V 6.8%", "topDipeptides": "LL 3.1%; AL 1.8%; GL 1.4%; LA 1.4%; LS 1.4%", "classifierProbIncreasing": 0.992, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9BU23/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "FCGBP": {"association": "Decreases with age", "proteinAccession": "Q9Y6R7", "proteinName": "IgGFc-binding protein", "sequenceLength": "5405", "topAac": "G 11.3%; V 8.5%; A 8.1%; C 8.0%; L 7.8%", "topDipeptides": "CG 1.6%; GC 1.4%; CP 1.2%; GG 1.1%; GL 1.1%", "classifierProbIncreasing": 0.926, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9Y6R7/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "GIYD1": {"association": "Increases with age", "proteinAccession": "Q9BQ83", "proteinName": "Structure-specific endonuclease subunit SLX1", "sequenceLength": "275", "topAac": "L 12.0%; P 11.6%; A 9.1%; R 9.1%; G 8.7%", "topDipeptides": "LR 2.6%; PP 2.6%; GP 2.2%; LL 1.8%; AH 1.5%", "classifierProbIncreasing": 0.974, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;synonym_exact_primary=SLX1A;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9BQ83/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "EZH2": {"association": "Decreases with age", "proteinAccession": "Q15910", "proteinName": "Histone-lysine N-methyltransferase EZH2", "sequenceLength": "746", "topAac": "E 8.3%; K 8.0%; D 7.1%; R 7.0%; S 6.7%", "topDipeptides": "SS 1.5%; DD 1.1%; EE 1.1%; RE 0.9%; RK 0.9%", "classifierProbIncreasing": 0.265, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q15910/entry", "compoundStatus": "website-only gene outside 95-gene compound scope; not scored in final ranking", "compounds": []}, "HCG2P7": {"association": "Increases with age", "proteinAccession": "", "proteinName": "", "sequenceLength": "", "topAac": "", "topDipeptides": "", "classifierProbIncreasing": null, "classifierPrediction": "", "mappingStatus": "missing_no_exact_uniprot_sequence", "uniprotUrl": "", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "MGAT2": {"association": "Decreases with age", "proteinAccession": "Q10469", "proteinName": "Alpha-1,6-mannosyl-glycoprotein 2-beta-N-acetylglucosaminyltransferase", "sequenceLength": "447", "topAac": "L 10.7%; V 7.2%; A 6.5%; R 6.5%; K 6.0%", "topDipeptides": "LV 1.6%; VL 1.6%; AG 1.1%; LR 1.1%; LT 1.1%", "classifierProbIncreasing": 0.844, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q10469/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "CD70": {"association": "Increases with age", "proteinAccession": "P32970", "proteinName": "CD70 antigen", "sequenceLength": "193", "topAac": "L 13.5%; G 8.8%; R 8.3%; Q 7.3%; S 7.3%", "topDipeptides": "LV 2.1%; TL 2.1%; AS 1.6%; CS 1.6%; GC 1.6%", "classifierProbIncreasing": 0.648, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P32970/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 50, "gene": "CD70", "compound": "MDX-1411", "evidence": "Direct binding", "total": 55.57, "geneScore": 7.57, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 8, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://conductscience.org/library/genes/970", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 51, "gene": "CD70", "compound": "Vorsetuzumab", "evidence": "Direct binding", "total": 55.57, "geneScore": 7.57, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 8, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://conductscience.org/library/genes/970", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 76, "gene": "CD70", "compound": "Cusatuzumab (ARGX-110)", "evidence": "Functional inhibition/activation", "total": 48.57, "geneScore": 7.57, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 8, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://go.drugbank.com/drugs/DB15100", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "SUPT5H": {"association": "Increases with age", "proteinAccession": "O00267", "proteinName": "Transcription elongation factor SPT5", "sequenceLength": "1087", "topAac": "E 9.4%; G 8.9%; S 7.9%; V 7.3%; P 7.0%", "topDipeptides": "EE 2.4%; TP 1.7%; SP 1.6%; GG 1.5%; GS 1.4%", "classifierProbIncreasing": 0.083, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/O00267/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 18, "gene": "SUPT5H", "compound": "SPI-18", "evidence": "Direct binding", "total": 61.57, "geneScore": 7.57, "evidenceScore": 35, "lifespanScore": 4, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + gene-level aging context only (not a compound lifespan effect) (4/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.cell.com/molecular-cell/fulltext/S1097-2765(19)30663-X", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 54, "gene": "SUPT5H", "compound": "SPI-21", "evidence": "Functional inhibition/activation", "total": 54.57, "geneScore": 7.57, "evidenceScore": 28, "lifespanScore": 4, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + gene-level aging context only (not a compound lifespan effect) (4/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.cell.com/molecular-cell/fulltext/S1097-2765(19)30663-X", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "CAPN3": {"association": "Increases with age", "proteinAccession": "P20807", "proteinName": "Calpain-3", "sequenceLength": "821", "topAac": "E 7.3%; L 7.2%; K 7.1%; D 6.9%; S 6.6%", "topDipeptides": "KL 1.0%; RN 1.0%; II 0.9%; KK 0.9%; LE 0.9%", "classifierProbIncreasing": 0.18, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P20807/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "CCDC120": {"association": "Increases with age", "proteinAccession": "Q96HB5", "proteinName": "Coiled-coil domain-containing protein 120", "sequenceLength": "630", "topAac": "P 14.3%; L 11.6%; A 10.5%; R 10.0%; S 10.0%", "topDipeptides": "PP 3.3%; LP 2.1%; RR 2.1%; AA 1.9%; AP 1.6%", "classifierProbIncreasing": 0.969, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q96HB5/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "LOC388969": {"association": "Increases with age", "proteinAccession": "", "proteinName": "", "sequenceLength": "", "topAac": "", "topDipeptides": "", "classifierProbIncreasing": null, "classifierPrediction": "", "mappingStatus": "missing_no_exact_uniprot_sequence", "uniprotUrl": "", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "JAK1": {"association": "Decreases with age", "proteinAccession": "P23458", "proteinName": "Tyrosine-protein kinase JAK1", "sequenceLength": "1154", "topAac": "L 9.7%; K 9.0%; E 8.2%; S 6.3%; I 5.7%", "topDipeptides": "LK 1.6%; KK 1.2%; NK 1.0%; DL 0.9%; KE 0.9%", "classifierProbIncreasing": 0.214, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P23458/entry", "compoundStatus": "website-only gene outside 95-gene compound scope; not scored in final ranking", "compounds": []}, "ZFYVE21": {"association": "Increases with age", "proteinAccession": "Q9BQ24", "proteinName": "Zinc finger FYVE domain-containing protein 21", "sequenceLength": "234", "topAac": "L 9.0%; R 8.5%; V 8.5%; E 6.8%; A 6.4%", "topDipeptides": "RR 2.1%; FL 1.7%; LV 1.7%; TV 1.7%; VP 1.7%", "classifierProbIncreasing": 0.724, "classifierPrediction": "Increases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9BQ24/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "VPS41": {"association": "Decreases with age", "proteinAccession": "P49754", "proteinName": "Vacuolar protein sorting-associated protein 41 homolog", "sequenceLength": "854", "topAac": "L 11.0%; E 9.8%; K 8.1%; I 7.3%; S 6.9%", "topDipeptides": "EE 1.6%; LL 1.5%; IL 1.3%; IS 1.2%; EI 1.1%", "classifierProbIncreasing": 0.3, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P49754/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 10, "gene": "VPS41", "compound": "DMBP (methyl 2,4-dihydroxy-3-(3-methyl-2-butenyl)-6-phenethylbenzoate)", "evidence": "Direct binding", "total": 66.34, "geneScore": 7.57, "evidenceScore": 35, "lifespanScore": 4, "aiChemicalScore": 0.4769, "aiPoints": 4.77, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + gene-level aging context only (not a compound lifespan effect) (4/20) + AI chemical score 0.477 (4.8/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://ars.els-cdn.com/content/image/1-s2.0-S2451945623000235-mmc5.pdf", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 78, "gene": "VPS41", "compound": "PB-340", "evidence": "Screening/chemical proteomics", "total": 46.57, "geneScore": 7.57, "evidenceScore": 20, "lifespanScore": 4, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Screening/chemical proteomics evidence (20/35) + gene-level aging context only (not a compound lifespan effect) (4/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.cell.com/cell-chemical-biology/pdf/S2451-9456(23)00031-4.pdf", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "TWSG1": {"association": "Decreases with age", "proteinAccession": "Q9GZX9", "proteinName": "Twisted gastrulation protein homolog 1", "sequenceLength": "223", "topAac": "C 10.8%; S 9.4%; L 9.0%; E 7.6%; V 6.7%", "topDipeptides": "CM 1.8%; EC 1.8%; SK 1.8%; TV 1.8%; VS 1.8%", "classifierProbIncreasing": 0.188, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q9GZX9/entry", "compoundStatus": "no compound evidence found in checked sources (95-gene V3 search)", "compounds": []}, "PDE7A": {"association": "Decreases with age", "proteinAccession": "Q13946", "proteinName": "High affinity 3',5'-cyclic-AMP phosphodiesterase 7A", "sequenceLength": "482", "topAac": "L 12.9%; S 10.0%; R 7.7%; A 5.6%; E 5.6%", "topDipeptides": "LS 1.7%; SS 1.5%; HL 1.2%; LF 1.2%; SL 1.2%", "classifierProbIncreasing": 0.472, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_no_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/Q13946/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 35, "gene": "PDE7A", "compound": "3-ethyl-2-(isopropylamino)-7-(pyridin-3-yl)thieno[3,2-d]pyrimidin-4(3H)-one", "evidence": "Direct binding", "total": 57.55, "geneScore": 7.55, "evidenceScore": 35, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Direct binding evidence (35/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pdbj.org/mine/summary/4y2b", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 42, "gene": "PDE7A", "compound": "Compound 26 (PDE7A-IN-1)", "evidence": "Functional inhibition/activation", "total": 56.41, "geneScore": 7.55, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.5863, "aiPoints": 5.86, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.586 (5.9/10) + verified source + gene importance 7.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11726384/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 44, "gene": "PDE7A", "compound": "BRL50481", "evidence": "Functional inhibition/activation", "total": 55.9, "geneScore": 7.55, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": 0.7353, "aiPoints": 7.35, "proofScore": 8, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + AI chemical score 0.735 (7.4/10) + verified source + gene importance 7.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC5650666/table/nlm-table-wrap-56/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 71, "gene": "PDE7A", "compound": "BC11 (podocarpane; Microsource 00100646)", "evidence": "Functional inhibition/activation", "total": 50.55, "geneScore": 7.55, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC2854023/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}, {"rank": 72, "gene": "PDE7A", "compound": "BC30", "evidence": "Functional inhibition/activation", "total": 50.55, "geneScore": 7.55, "evidenceScore": 28, "lifespanScore": 0, "aiChemicalScore": null, "aiPoints": 0.0, "proofScore": 10, "proteinScore": 5, "reason": "Functional inhibition/activation evidence (28/35) + no lifespan/healthspan evidence found in checked sources (0/20) + no AI chemical score: no verified small-molecule SMILES (0/10) + verified source + gene importance 7.5/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://pmc.ncbi.nlm.nih.gov/articles/PMC2854023/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}, "MATR3": {"association": "Decreases with age", "proteinAccession": "P43243", "proteinName": "Matrin-3", "sequenceLength": "847", "topAac": "S 9.7%; L 9.2%; E 8.1%; K 7.8%; D 7.7%", "topDipeptides": "KK 1.5%; LS 1.3%; SS 1.3%; GP 1.2%; LL 1.2%", "classifierProbIncreasing": 0.25, "classifierPrediction": "Decreases with age", "mappingStatus": "reviewed;primary_gene_exact;refseq_xref_match", "uniprotUrl": "https://www.uniprot.org/uniprotkb/P43243/entry", "compoundStatus": "has scored named compound(s), pending/under review", "compounds": [{"rank": 67, "gene": "MATR3", "compound": "MOLIBRESIB", "evidence": "Screening/chemical proteomics", "total": 52.17, "geneScore": 7.6, "evidenceScore": 20, "lifespanScore": 4, "aiChemicalScore": 0.557, "aiPoints": 5.57, "proofScore": 10, "proteinScore": 5, "reason": "Screening/chemical proteomics evidence (20/35) + gene-level aging context only (not a compound lifespan effect) (4/20) + AI chemical score 0.557 (5.6/10) + verified source + gene importance 7.6/20 + verified reviewed UniProt sequence; AAC/DPC available (5/5)", "proofUrl": "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL1232461/", "proofLabel": "Source", "reviewStatus": "pending", "proofLevel": "verified_from_source"}]}};

function finalEscapeHtml(value) {
    return String(value == null ? "" : value)
        .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}
function finalScoreBreakdown(row) {
    return "Gene " + row.geneScore + "/20 · Evidence " + row.evidenceScore + "/35 · Lifespan/aging "
        + row.lifespanScore + "/20 · AI chemical " + row.aiPoints + "/10"
        + (row.aiChemicalScore == null ? " (no verified SMILES)" : " (score " + Number(row.aiChemicalScore).toFixed(3) + ")")
        + " · Proof " + row.proofScore + "/10 · Protein " + row.proteinScore + "/5";
}
function finalProofLink(row) {
    if (!row.proofUrl) return "Not available";
    return '<a href="' + finalEscapeHtml(row.proofUrl) + '" target="_blank" rel="noopener noreferrer">'
        + finalEscapeHtml(row.proofLabel || "Source") + "</a>";
}
function finalEvidenceBadge(evidence) {
    const key = String(evidence || "").toLowerCase();
    let cls = "badge-evidence--other";
    if (key.indexOf("direct") === 0) cls = "badge-evidence--direct";
    else if (key.indexOf("functional") === 0) cls = "badge-evidence--functional";
    else if (key.indexOf("screening") === 0) cls = "badge-evidence--screening";
    else if (key.indexOf("computational") === 0) cls = "badge-evidence--computational";
    else if (key.indexOf("indirect") === 0) cls = "badge-evidence--indirect";
    return '<span class="badge-evidence ' + cls + '">' + finalEscapeHtml(evidence) + "</span>";
}
function finalReviewBadge() {
    return '<span class="badge-review">Pending / under review</span>';
}
function finalPrioritizationSectionHtml() {
    const rows = FINAL_TOP20.map(function (row) {
        return "<tr><td>" + row.rank + "</td><td><button class=\"gene-button\" data-symbol=\""
            + finalEscapeHtml(row.gene) + "\">" + finalEscapeHtml(row.gene) + "</button></td><td><strong>"
            + finalEscapeHtml(row.compound) + "</strong><br>" + finalEvidenceBadge(row.evidence)
            + " " + finalReviewBadge() + "</td>"
            + "<td><span class=\"priority-score\">" + Number(row.total).toFixed(1) + "</span><br>"
            + "<span class=\"priority-breakdown\">" + finalEscapeHtml(finalScoreBreakdown(row)) + "</span></td>"
            + "<td>" + finalEscapeHtml(row.reason) + "</td><td>" + finalProofLink(row) + "</td></tr>";
    }).join("");
    return '<section class="info-section" id="prioritization">'
        + '<h2 class="section-title">Final Prioritization &mdash; Gene + Protein + Compound AI</h2>'
        + '<p class="section-lead">One transparent score out of 100 ranks 85 named gene&ndash;compound records for research follow-up: gene importance 20 + compound evidence strength 35 + lifespan/aging evidence 20 + AI chemical score 10 + proof completeness 10 + protein sequence features 5. Evidence strength dominates the AI chemical score, so a computational-only compound cannot outrank direct-binding proof on chemistry alone.</p>'
        + '<div class="info-warning"><strong>Research prioritization only.</strong> A high score means &ldquo;study this first&rdquo;, not that a compound reverses aging, is safe, or works in humans. Every compound here is pending / under review, not approved. Lifespan evidence is from model organisms. The compound AI model was modest (ROC-AUC 0.624 random split, 0.561 scaffold split) and the protein classifier was modest (ROC-AUC about 0.70).</div>'
        + '<div class="table-scroll"><table class="info-table priority-table"><thead><tr><th>Rank</th><th>Gene</th><th>Compound</th><th>Final score / 100 and breakdown</th><th>Why this rank? (explainable reason)</th><th>Proof</th></tr></thead><tbody>'
        + rows + "</tbody></table></div>"
        + '<p class="info-note">Top 20 shown. 54 genes had no compound evidence in the checked sources, 4 genes had only unnamed ChEMBL rows (no name was invented), and 5 website-only genes were outside the 95-gene compound scope; those genes are listed honestly in the gene-level summary rather than given a fake compound score. Click a gene name to see its protein AAC/DPC summary, compound AI scores and final priority scores.</p>'
        + "</section>";
}
function finalGeneHtml(symbol) {
    const data = FINAL_GENE_DATA[symbol];
    if (!data) return "";
    let proteinHtml;
    if (data.proteinAccession) {
        proteinHtml = "<p><strong>UniProt:</strong> " + (data.uniprotUrl
            ? '<a href="' + finalEscapeHtml(data.uniprotUrl) + '" target="_blank" rel="noopener noreferrer">' + finalEscapeHtml(data.proteinAccession) + "</a>"
            : finalEscapeHtml(data.proteinAccession))
            + " &mdash; " + finalEscapeHtml(data.proteinName) + "</p>"
            + "<p><strong>Sequence length:</strong> " + finalEscapeHtml(data.sequenceLength) + " amino acids</p>"
            + "<p><strong>Top amino acids (AAC):</strong> " + finalEscapeHtml(data.topAac) + "</p>"
            + "<p><strong>Top dipeptides (DPC):</strong> " + finalEscapeHtml(data.topDipeptides) + "</p>"
            + (data.classifierProbIncreasing == null ? "" :
                "<p><strong>Protein-feature classifier:</strong> probability increasing with age "
                + Number(data.classifierProbIncreasing).toFixed(3) + " (prediction: "
                + finalEscapeHtml(data.classifierPrediction) + "). AAC/DPC model ROC-AUC was about 0.70; this is a research signal, not proof of mechanism.</p>")
            + "<p><strong>Mapping:</strong> " + finalEscapeHtml(data.mappingStatus) + "</p>";
    } else {
        proteinHtml = "<p>No verified UniProt sequence was found for this gene, so AAC/DPC features are left blank rather than invented.</p>";
    }
    let compoundsHtml;
    if (data.compounds && data.compounds.length) {
        compoundsHtml = data.compounds.map(function (row) {
            return '<div class="compound-item"><h3>#' + row.rank + " " + finalEscapeHtml(row.compound)
                + ' <span class="priority-score">' + Number(row.total).toFixed(1) + " / 100</span></h3>"
                + "<p>" + finalEvidenceBadge(row.evidence) + " " + finalReviewBadge() + "</p>"
                + "<p><strong>Score breakdown:</strong> " + finalEscapeHtml(finalScoreBreakdown(row)) + "</p>"
                + "<p><strong>Why this rank?</strong> " + finalEscapeHtml(row.reason) + "</p>"
                + "<p><strong>Proof:</strong> " + finalProofLink(row) + "</p><hr></div>";
        }).join("");
    } else {
        compoundsHtml = "<p>" + finalEscapeHtml(data.compoundStatus) + ". No final compound score is shown for this gene.</p>";
    }
    return '<div class="details-card"><h2>Protein Features (AAC / DPC)</h2>' + proteinHtml + "</div>"
        + '<div class="details-card"><h2>Final Prioritization Score</h2>'
        + "<p>Combined score out of 100: gene importance 20 + evidence 35 + lifespan/aging 20 + AI chemical 10 + proof 10 + protein 5. Research prioritization only; compounds remain pending / under review.</p>"
        + compoundsHtml + "</div>";
}
// ===== End final prioritization static data =====



// ===== Tabbed website navigation (shopping-style category pages) =====
// Static JS only: no backend change, no external assets. Hash routing:
// #dashboard #genes #age-prediction #protein-features #prioritization
// #related-work #limitations  (old #gene-ranking also opens Gene Ranking)
const TAB_IDS = ["dashboard","genes","age-prediction","protein-features","prioritization","related-work","limitations"];
let activateTabImpl = null;
function tabFromHash() {
    const h = String(window.location.hash || "").replace(/^#/, "");
    if (h === "gene-ranking") return "genes";
    return TAB_IDS.indexOf(h) >= 0 ? h : "dashboard";
}
function activateTab(name, updateHash, shouldScroll) {
    if (activateTabImpl) activateTabImpl(name, updateHash, shouldScroll);
}
window.addEventListener("hashchange", function () {
    // Back/forward or a pasted #tab link: show that tab and go to its data start.
    activateTab(tabFromHash(), false, true);
});
// ===== Sticky top header + tabs (v4) =====
// The top .main-header box (index.html, before #app) and the tab bar
// (inside #app) are separate elements, so CSS alone cannot know the
// header's exact height at every screen width. Measure both and expose
// them as CSS variables: style.css sticks the header at top:0 and the
// tab bar (line/background exactly as v3, not changed) at
// top:var(--main-header-height), directly under it,
// and scroll-margin uses header + tab heights. CSS fallbacks cover
// the moment before this runs. No index.html/backend change needed.
let stickySizeObserver = null;
const stickyObservedEls = (typeof WeakSet !== "undefined") ? new WeakSet() : null;
function updateStickyHeaderVars() {
    const headerEl = document.querySelector(".main-header");
    const navEl = document.querySelector(".tab-nav");
    const headerHeight = headerEl ? headerEl.offsetHeight : 0;
    const navHeight = navEl ? navEl.offsetHeight : 0;
    if (document.documentElement && document.documentElement.style) {
        if (headerHeight > 0) {
            document.documentElement.style.setProperty("--main-header-height", headerHeight + "px");
        }
        if (navHeight > 0) {
            document.documentElement.style.setProperty("--tab-nav-height", navHeight + "px");
        }
    }
    return { headerHeight: headerHeight, navHeight: navHeight };
}
function watchStickyHeaderSize() {
    updateStickyHeaderVars();
    if (typeof ResizeObserver === "undefined") return;
    if (!stickySizeObserver) {
        stickySizeObserver = new ResizeObserver(function () { updateStickyHeaderVars(); });
    }
    [document.querySelector(".main-header"), document.querySelector(".tab-nav")].forEach(function (el) {
        if (el && stickyObservedEls && !stickyObservedEls.has(el)) {
            stickyObservedEls.add(el);
            stickySizeObserver.observe(el);
        }
    });
}
window.addEventListener("resize", updateStickyHeaderVars, { passive: true });
window.addEventListener("orientationchange", updateStickyHeaderVars, { passive: true });
if (document.fonts && document.fonts.ready && document.fonts.ready.then) {
    document.fonts.ready.then(updateStickyHeaderVars);
}
if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", watchStickyHeaderSize);
} else {
    watchStickyHeaderSize();
}
function proteinFeaturesSectionHtml() {
    return '<section class="info-section" id="protein-features-content">'
    + '<h2 class="section-title">Protein Features &mdash; AAC / DPC / k-mer</h2>'
    + '<p class="section-lead">We converted each candidate protein sequence into numbers using bioinformatics feature engineering, then asked: can protein composition alone predict whether a gene increases or decreases with age? Answer: partly &mdash; better than guessing, but far from perfect. This is a research signal, not proof of aging mechanism and not a clinical test.</p>'
    + '<div class="mini-stats">'
    + '<div class="mini-stat"><div class="mini-stat-value">89 / 100</div><p>Verified UniProt sequences</p></div>'
    + '<div class="mini-stat"><div class="mini-stat-value">555</div><p>Full features per protein</p></div>'
    + '<div class="mini-stat"><div class="mini-stat-value">~0.70</div><p>Best classifier ROC-AUC</p></div>'
    + '<div class="mini-stat"><div class="mini-stat-value">11</div><p>Missing, left blank</p></div>'
    + '</div>'
    + '<h3>What AAC, DPC and k-mer mean</h3>'
    + '<p><strong>AAC &mdash; Amino Acid Composition (20 numbers):</strong> frequency of each amino acid. Example: COL9A2 (UniProt Q14055, 689 amino acids) is 29.5% glycine (G) and 20.0% proline (P), typical for a collagen.</p>'
    + '<p><strong>DPC &mdash; Dipeptide Composition (400 numbers):</strong> frequency of each adjacent amino-acid pair, keeping a little local order. Example: COL9A2 top dipeptides are PG 11.6%, GP 8.1%, PP 3.5%.</p>'
    + '<p><strong>Reduced-alphabet 3-mer (125 numbers):</strong> amino acids grouped into 5 classes, then every 3-class word counted &mdash; the same word-frequency idea as n-grams in NLP, applied to a biological language. Plus 10 physicochemical summaries (length, approximate molecular weight, hydrophobicity, charge fractions, approximate pI). Feature sets: AAC+phys = 30, full AAC+DPC+k-mer+phys = 555.</p>'
    + '<p class="info-note">PSSM was not computed or faked: it needs an evolutionary profile from searching a large sequence database (BLAST / PSI-BLAST style), so it is future work for a few top proteins.</p>'
    + '<h3>Sequences: coverage and missing proteins</h3>'
    + '<p>Source: UniProt, human, exact gene-name match required, reviewed entries, with accession and entry link for every protein. <strong>89 of 100</strong> candidate genes have a verified sequence (47 increasing with age, 42 decreasing; 80 primary-gene exact, 9 synonym/renamed mappings such as FAM38A &rarr; PIEZO1). <strong>11 are missing and left blank, not invented:</strong> LOC650761, LOC196549, LOC344405, LOC647389, LOC441087, LOC652184, LOC730996, LOC391157, MGC52000, HCG2P7, LOC388969 &mdash; mostly LOC / pseudogene-style symbols. The canonical UniProt sequence is not guaranteed to be the exact RefSeq isoform, so exact isoform identity is not claimed.</p>'
    + '<h3>Asparagine finding (exploratory)</h3>'
    + '<p>Comparing 47 increasing vs 42 decreasing genes across 420 AAC/DPC features with FDR correction, only <strong>3 of 420</strong> survive q &lt; 0.05, all asparagine-related and higher in decreasing-with-age genes: AAC_N median 0.0269 vs 0.0414 (q = 0.022), DPC_NI (q = 0.022) and DPC_NA (q = 0.036). With n=89 this is an exploratory association, not proof that asparagine causes aging direction.</p>'
    + '<h3>Classifier: predict age direction from protein features</h3>'
    + '<p>Repeated stratified 5-fold cross-validation &times; 10, scaling inside each training fold. Majority baseline (always guess &ldquo;increases&rdquo;): accuracy 0.528, ROC-AUC 0.50.</p>'
    + '<div class="table-scroll"><table class="info-table"><thead><tr><th>Feature set</th><th>Model</th><th>Accuracy</th><th>Balanced acc.</th><th>ROC-AUC</th><th>F1</th></tr></thead><tbody>'
    + '<tr><td>AAC+phys (30)</td><td>Logistic Regression</td><td>0.598</td><td>0.597</td><td>0.613</td><td>0.622</td></tr>'
    + '<tr><td>AAC+phys (30)</td><td>Random Forest</td><td><strong>0.640</strong></td><td><strong>0.638</strong></td><td>0.695</td><td>0.667</td></tr>'
    + '<tr><td>AAC+phys (30)</td><td>SVM RBF</td><td>0.616</td><td>0.610</td><td>0.687</td><td>0.665</td></tr>'
    + '<tr><td>AAC+phys (30)</td><td>KNN k=5</td><td>0.604</td><td>0.601</td><td>0.650</td><td>0.637</td></tr>'
    + '<tr><td>Full (555)</td><td>Logistic Regression</td><td>0.615</td><td>0.613</td><td>0.654</td><td>0.635</td></tr>'
    + '<tr><td>Full (555)</td><td>Random Forest</td><td>0.624</td><td>0.618</td><td>0.690</td><td>0.663</td></tr>'
    + '<tr><td>Full (555)</td><td>SVM RBF</td><td>0.634</td><td>0.625</td><td><strong>0.698</strong></td><td>0.687</td></tr>'
    + '<tr><td>Full (555)</td><td>KNN k=5</td><td>0.612</td><td>0.597</td><td>0.674</td><td>0.704</td></tr>'
    + '</tbody></table></div>'
    + '<div class="info-warning"><strong>Honest reading:</strong> protein composition carries a modest real signal (best ROC-AUC about 0.70, accuracy about 0.62&ndash;0.64 vs 0.528 baseline). Adding DPC/k-mer did not clearly beat simple AAC at n=89. Excluding the 9 synonym-mapped proteins, ROC-AUC drops to about 0.60&ndash;0.63 &mdash; quote both numbers, not only the higher one.</div>'
    + '<p>Use the <strong>Gene Ranking</strong> tab and click any gene to see its protein AAC/DPC summary, classifier probability, compounds and final prioritization score. Genes with no verified sequence show that honestly instead of invented features.</p>'
    + '</section>';
}
// ===== End tabbed navigation helpers =====

document.addEventListener("DOMContentLoaded", async () => {
    const app = document.getElementById("app");

    app.innerHTML = "<h1>Human Aging AI Platform</h1><p>Loading research data...</p>";

    try {
        // Fetch statistics and gene rankings together
        const [statsResponse, rankingResponse] = await Promise.all([
            fetch("/api/gene-candidates/statistics"),
            fetch("/api/gene-candidates/ranking")
        ]);

        if (!statsResponse.ok || !rankingResponse.ok) {
            throw new Error("Unable to load research data.");
        }

        const stats = await statsResponse.json();
        const rankingData = await rankingResponse.json();

        const genes = rankingData.ranked_genes;

        if (!Array.isArray(genes)) {
            throw new Error("Gene ranking data has an unexpected format.");
        }

        // Display statistics and gene ranking table
        app.innerHTML = `
            <nav class="tab-nav" aria-label="Project sections">
                <div class="tab-nav-inner" role="tablist" aria-label="Human Aging AI sections">
                    <button type="button" class="tab-button" role="tab" id="tab-dashboard" data-tab-target="dashboard" aria-controls="panel-dashboard" aria-selected="true">Dashboard</button>
                    <button type="button" class="tab-button" role="tab" id="tab-genes" data-tab-target="genes" aria-controls="panel-genes" aria-selected="false" tabindex="-1">Gene Ranking</button>
                    <button type="button" class="tab-button" role="tab" id="tab-age-prediction" data-tab-target="age-prediction" aria-controls="panel-age-prediction" aria-selected="false" tabindex="-1">Age Prediction</button>
                    <button type="button" class="tab-button" role="tab" id="tab-protein-features" data-tab-target="protein-features" aria-controls="panel-protein-features" aria-selected="false" tabindex="-1">Protein Features</button>
                    <button type="button" class="tab-button" role="tab" id="tab-prioritization" data-tab-target="prioritization" aria-controls="panel-prioritization" aria-selected="false" tabindex="-1">Compounds / Prioritization</button>
                    <button type="button" class="tab-button" role="tab" id="tab-related-work" data-tab-target="related-work" aria-controls="panel-related-work" aria-selected="false" tabindex="-1">Related Work</button>
                    <button type="button" class="tab-button" role="tab" id="tab-limitations" data-tab-target="limitations" aria-controls="panel-limitations" aria-selected="false" tabindex="-1">Limitations</button>
                </div>
            </nav>
            <div id="main-view">
            <section class="tab-panel" id="panel-dashboard" role="tabpanel" aria-labelledby="tab-dashboard">
            <header class="dashboard-header platform-hero" id="platform-hero">
                <h1>Human Aging AI Platform</h1>
                <p class="dashboard-subtitle">Aging genes &rarr; proteins &rarr; prioritized anti-aging compounds, with proof. Research prioritization only — not a claim that a compound reverses aging or is clinically effective.</p>
                <p class="dashboard-framework">An explainable machine learning framework for predicting age from gene expression and prioritizing aging-related compounds.</p>
                <span class="dashboard-note">New compounds are shown as under review, not approved.</span>
            </header>
            <div class="project-summary">
                <h2 class="section-title">Project Summary</h2>
                <p class="section-lead">This platform helps aging researchers decide what to investigate first: AI finds important aging-related genes, maps them to protein targets, finds compounds that interact with those targets, and prioritizes them with proof. It does not directly create an anti-aging drug. Choose a section above &mdash; like categories on a shopping website &mdash; or use a quick link below.</p>
                <div class="quick-links">
                    <button type="button" class="quick-link" data-tab-target="genes"><strong>Gene Ranking</strong><span>Search 100 candidate genes; click a gene for protein + compounds</span></button>
                    <button type="button" class="quick-link" data-tab-target="age-prediction"><strong>Age Prediction</strong><span>Honest MAE 9.76 inside, 16.78 on new people</span></button>
                    <button type="button" class="quick-link" data-tab-target="protein-features"><strong>Protein Features</strong><span>AAC / DPC / k-mer for 89 of 100 proteins, AUC ~0.70</span></button>
                    <button type="button" class="quick-link" data-tab-target="prioritization"><strong>Compounds / Prioritization</strong><span>Top 20 ranked gene&ndash;compound records, score / 100</span></button>
                    <button type="button" class="quick-link" data-tab-target="related-work"><strong>Related Work</strong><span>8 research papers with DOI links</span></button>
                    <button type="button" class="quick-link" data-tab-target="limitations"><strong>Limitations</strong><span>What this project does not prove</span></button>
                </div>
            </div>


            <div class="statistics">
                <div class="stat-card stat-card--navy">
                    <div class="stat-value">${stats.total_genes}</div>
                    <p class="stat-label">Total Candidate Genes</p>
                </div>

                <div class="stat-card stat-card--teal">
                    <div class="stat-value">${stats.significant_genes}</div>
                    <p class="stat-label">Statistically Significant</p>
                </div>

                <div class="stat-card stat-card--teal">
                    <div class="stat-value">${stats.exploratory_genes}</div>
                    <p class="stat-label">Exploratory Genes</p>
                </div>

                <div class="stat-card stat-card--green">
                    <div class="stat-value">${stats.increasing_with_age}</div>
                    <p class="stat-label">Increasing With Age</p>
                </div>

                <div class="stat-card stat-card--rose">
                    <div class="stat-value">${stats.decreasing_with_age}</div>
                    <p class="stat-label">Decreasing With Age</p>
                </div>
            </div>

            <div class="charts-grid">
<div class="chart-container">
    <h2>Gene Correlation Distribution</h2>
    <p>Distribution of correlation values across 100 candidate genes</p>
    <canvas id="correlationHistogram"></canvas>
</div>
<div class="chart-container">
    <h2>Top 10 Genes by Correlation</h2>
    <p>Strongest age associations, by absolute Spearman correlation</p>
    <canvas id="topGenesChart"></canvas>
</div>
            </div>
            </section>
            <section class="tab-panel" id="panel-genes" role="tabpanel" aria-labelledby="tab-genes" hidden>
            <h2 class="section-title" id="gene-ranking">Gene Ranking</h2>
            <p class="section-lead">
                ${rankingData.total_ranked_genes} candidate genes
                ranked by adjusted p-value.
            </p>
            <div class="table-toolbar">
            <select id="age-filter" style="padding: 10px; margin: 5px;">
    <option value="all">All Genes</option>
    <option value="increasing">Increasing With Age</option>
    <option value="decreasing">Decreasing With Age</option>
</select>
<select id="gene-sort" style="padding: 10px; margin: 5px;">
    <option value="default">Default Ranking</option>
    <option value="highest">Highest Correlation</option>
    <option value="lowest">Lowest Correlation</option>
    <option value="pvalue">Strongest Statistical Evidence</option>
</select>
    <input
        type="text"
        id="gene-search"
        placeholder="Search gene (e.g. COL9A2)"
        style="padding: 10px; width: 250px;"
    >

    <button id="search-button">Search</button>
    <button id="clear-search">Clear</button>
</div>

<p id="search-message"></p>
            <div style="overflow-x:auto;">
                <table border="1" cellpadding="8" cellspacing="0"
                    style="width:100%; border-collapse:collapse;">
                    <thead>
                        <tr>
                            <th>Rank</th>
                            <th>Gene</th>
                            <th>Correlation</th>
                            <th>Adjusted P-value</th>
                            <th>Age Association</th>
                            <th>Status</th>
                            <th>Protein Accession</th>
                        </tr>
                    </thead>

                    <tbody id="gene-table-body">
                        ${genes.map(gene => `
                            <tr>
                                <td>${gene.rank}</td>
                               <td>
    <button class="gene-button" data-symbol="${gene.symbol}">
        ${gene.symbol}
    </button>
</td>
                                <td>${Number(gene.spearman_correlation).toFixed(4)}</td>
                                <td>${Number(gene.adjusted_p_value).toExponential(3)}</td>
                                <td>${gene.age_association}</td>
                                <td>${gene.evidence_status}</td>
                                <td>${gene.protein_accession || "Not available"}</td>
                            </tr>
                        `).join("")}
                    </tbody>
                </table>
            </div>

            </section>
            <section class="tab-panel" id="panel-age-prediction" role="tabpanel" aria-labelledby="tab-age-prediction" hidden>
            <section class="info-section" id="age-prediction">
                <h2 class="section-title">Age Prediction from Gene Expression</h2>
                <p class="section-lead">Explainable machine learning models were trained to predict a person's age from whole-blood gene expression, then tested honestly inside the data and on a completely different cohort. This is research prioritization only &mdash; not a clinical age test, not proof of biological age, and not a claim that any compound reverses aging.</p>
                <div class="info-callout">
                    <strong>How to read MAE:</strong> MAE (mean absolute error) is the average number of years the model's age guess is wrong by &mdash; lower is better. R&sup2; = 0 means no better than guessing the average age; negative means worse. r shows whether older people are ranked older.
                </div>

                <h3>Datasets</h3>
                <div class="table-scroll"><table class="info-table">
                    <thead><tr><th>Cohort</th><th>People (n)</th><th>Mean age</th><th>Age range</th><th>Data</th></tr></thead>
                    <tbody>
                        <tr><td>GEO GSE58137</td><td>106</td><td>42.98 years</td><td>18.2&ndash;62.5 years</td><td>Whole blood, GPL10558</td></tr>
                        <tr><td>GEO GSE33828 (Rotterdam Study III)</td><td>880</td><td>59.80 years</td><td>46.5&ndash;89.4 years</td><td>Whole blood, GPL10558 (same platform)</td></tr>
                        <tr><td><strong>Combined (v3)</strong></td><td><strong>986</strong></td><td>&mdash;</td><td>&mdash;</td><td><strong>12,265 common genes</strong> present in both cohorts</td></tr>
                    </tbody>
                </table></div>

                <h3>Honest headline results &mdash; read the validation type beside every number</h3>
                <div class="table-scroll"><table class="info-table">
                    <thead><tr><th>Test</th><th>Model</th><th>MAE (years)</th><th>R&sup2;</th><th>r</th><th>What it means</th></tr></thead>
                    <tbody>
                        <tr><td>Inside GSE58137 (v2, leak-free cross-validation, n=106)</td><td>Elastic Net, all genes</td><td>9.76 &plusmn; 1.55</td><td>0.119</td><td>0.434</td><td>Better than guessing the average age (baseline MAE 10.98).</td></tr>
                        <tr><td>External: trained on 106, tested unchanged on 880 new Rotterdam people</td><td>Elastic Net, all genes (harmonised)</td><td>16.78</td><td>-4.33</td><td>0.259</td><td><strong>Did not generalise.</strong> Worse than guessing the Rotterdam average age (MAE 6.21); guesses were about 17 years too young (bias -16.69).</td></tr>
                        <tr><td>Leave-one-cohort-out (v3): train 106 &rarr; test 880, raw</td><td>Lasso, all common genes (best LOCO MAE this direction)</td><td>12.63</td><td>-2.50</td><td>0.242</td><td>Improved on 16.78, but still far worse than guessing the Rotterdam mean (6.21).</td></tr>
                        <tr><td>Leave-one-cohort-out (v3): train 880 &rarr; test 106, raw</td><td>Elastic Net / Lasso, all common genes</td><td>15.78 / 15.64</td><td>-1.36 / -1.32</td><td>0.482 / 0.490</td><td>Age <em>ranking</em> transfers partly when training on 880 people, but absolute ages are shifted about +16 years.</td></tr>
                        <tr><td>Pooled cross-validation (v3, both cohorts in train and test, harmonised)</td><td>SVR (PCA-50) / Elastic Net</td><td>6.21 / 6.66</td><td>0.30 / 0.13</td><td>0.583 / 0.372</td><td><strong>Pooled is easier &mdash; this is NOT external performance.</strong> Baseline MAE 7.21.</td></tr>
                    </tbody>
                </table></div>
                <div class="info-warning">
                    <strong>Warning about the 5.84 number:</strong> pooled <em>raw</em> Elastic Net MAE was 5.84 years (R&sup2; 0.44, r 0.688), but that is a cohort shortcut &mdash; from raw expression levels the model can tell which cohort a sample came from, and cohort identity carries the cohort mean age (about 43 vs 60). It will not work on a genuinely new cohort, as leave-one-cohort-out proves, so 5.84 is not the headline result.
                </div>
                <p class="info-note">Candidate-gene models (for example Elastic Net MAE 8.02 in v2) are <strong>leakage-flagged</strong> because the 100 candidate genes were chosen using all 106 samples, so they are not quoted as the real result. The published 9-gene panel (LRRN3, CD248, LEF1, CCR7, CD27, VAMP5, NELL2, GZMH, MYC) gave leak-free Elastic Net MAE 10.24 (R&sup2; 0.034, r 0.388) inside GSE58137.</p>

                <h3>Models compared in v3</h3>
                <p>Elastic Net and Lasso (all 12,265 common genes) are the main models. Random Forest and XGBoost used the top 500 genes selected inside the training data only; KNN and SVR used the first 50 principal components (PCA-50); the ensemble is the mean of Elastic Net and XGBoost. No deep learning was used: even 986 pooled people is far below the thousands used by deep-learning papers, and the original training cohort had only 106 people.</p>
                <div class="table-scroll"><table class="info-table">
                    <thead><tr><th>Model</th><th>Pooled harmonised CV MAE</th><th>Pooled R&sup2; / r</th><th>LOCO raw train 106 &rarr; test 880 MAE</th><th>LOCO r</th></tr></thead>
                    <tbody>
                        <tr><td>Elastic Net (all common genes)</td><td>6.66</td><td>0.13 / 0.372</td><td>14.83</td><td>0.262</td></tr>
                        <tr><td>Lasso (all common genes)</td><td>6.65</td><td>0.14 / 0.390</td><td>12.63</td><td>0.242</td></tr>
                        <tr><td>Random Forest (top-500 genes)</td><td>6.58</td><td>0.15 / 0.402</td><td>16.61</td><td>0.263</td></tr>
                        <tr><td>XGBoost (top-500 genes)</td><td>6.47</td><td>0.19 / 0.448</td><td>14.73</td><td>0.313</td></tr>
                        <tr><td>KNN (PCA-50)</td><td>6.66</td><td>0.20 / 0.475</td><td>14.67</td><td>-0.008</td></tr>
                        <tr><td>SVR (PCA-50)</td><td>6.21</td><td>0.30 / 0.583</td><td>12.67</td><td>0.151</td></tr>
                        <tr><td>Ensemble (Elastic Net + XGBoost)</td><td>6.46</td><td>0.18 / 0.438</td><td>14.76</td><td>0.320</td></tr>
                        <tr><td>Baseline (predict training mean age)</td><td>7.21</td><td>-0.01 / 0.000</td><td>16.82</td><td>0.000</td></tr>
                    </tbody>
                </table></div>
                <p class="info-note">Harmonisation (per-cohort gene z-scoring) removes lab/study ruler differences, but it also removes the cohort-mean age signal, so harmonised leave-one-cohort-out predictions stay centred near the training mean age. That is why raw and harmonised results must be read together: MAE for absolute age, r for ranking. Harmonisation also needs a whole reference cohort, so it is not a single-patient website predictor.</p>

                <h3>Which genes drive the model? (explainability)</h3>
                <p>In the final pooled harmonised Elastic Net (986 people, 147 non-zero coefficients out of 12,265 genes), the top genes by mean |SHAP| were CD248, LRRN3 and VAMP5 &mdash; all three are published-panel genes and each was in the top 20 in 10/10 pooled cross-validation folds. These are model-importance genes; they are not added to the candidate gene ranking.</p>
                <div class="table-scroll"><table class="info-table">
                    <thead><tr><th>Gene</th><th>Direction with age</th><th>Mean |SHAP|</th><th>Top-20 in folds</th></tr></thead>
                    <tbody>
                        <tr><td>CD248</td><td>Decreases</td><td>0.547</td><td>10/10</td></tr>
                        <tr><td>LRRN3</td><td>Decreases</td><td>0.397</td><td>10/10</td></tr>
                        <tr><td>VAMP5</td><td>Increases</td><td>0.382</td><td>10/10</td></tr>
                        <tr><td>AGPAT4</td><td>Increases</td><td>0.312</td><td>10/10</td></tr>
                        <tr><td>FBLN2</td><td>Decreases</td><td>0.282</td><td>10/10</td></tr>
                        <tr><td>FCGBP</td><td>Decreases</td><td>0.258</td><td>7/10</td></tr>
                        <tr><td>CD8B</td><td>Decreases</td><td>0.223</td><td>10/10</td></tr>
                    </tbody>
                </table></div>
                <p class="info-note">In the earlier v2 candidate-gene model, SHAP top genes were BAG1, FCGBP, CD248, MKRN2 and PHGDH, and BAG1, FCGBP, MKRN2, PHGDH and CC2D1B were in the top 20 in 25/25 folds. Use the Gene Ranking tab search to look up a candidate gene's protein and compounds.</p>
            </section>
            </section>
            <section class="tab-panel" id="panel-protein-features" role="tabpanel" aria-labelledby="tab-protein-features" hidden>
            ${proteinFeaturesSectionHtml()}
            </section>
            <section class="tab-panel" id="panel-prioritization" role="tabpanel" aria-labelledby="tab-prioritization" hidden>
            ${finalPrioritizationSectionHtml()}
            </section>
            <section class="tab-panel" id="panel-related-work" role="tabpanel" aria-labelledby="tab-related-work" hidden>
            <section class="info-section" id="related-work">
                <h2 class="section-title">Related Work</h2>
                <p class="section-lead">Eight published papers shaped this project. The main lesson: age clocks often work inside their own study and then fail on new people, so honest external testing matters more than a flattering internal score. MAE, median error and MAD are different measures and are labelled as each paper reported them.</p>
                <div class="table-scroll"><table class="info-table">
                    <thead><tr><th>Paper</th><th>Data / n</th><th>Method</th><th>Reported result</th><th>What it teaches us</th></tr></thead>
                    <tbody>
                        <tr><td>Horvath (2013) &mdash; DNA methylation clock, for comparison<br><a href="https://doi.org/10.1186/gb-2013-14-10-r115" target="_blank" rel="noopener noreferrer">DOI: 10.1186/gb-2013-14-10-r115</a></td><td>51 tissues, methylation; n=7,844, ages 0&ndash;100</td><td>Elastic Net, 353 CpGs</td><td>Test r 0.96, median error 3.6 years</td><td>Methylation clocks are far more accurate, but they use a different data type and thousands of samples &mdash; not a fair target here.</td></tr>
                        <tr><td>Hannum et al. (2013) &mdash; blood methylation clock<br><a href="https://doi.org/10.1016/j.molcel.2012.10.016" target="_blank" rel="noopener noreferrer">DOI: 10.1016/j.molcel.2012.10.016</a></td><td>Whole blood methylation; n=656, ages 19&ndash;101</td><td>Elastic Net, 71 CpGs + sex, BMI</td><td>Test r 0.91, MAD 4.9 years</td><td>Even classic clocks use Elastic Net &mdash; the difference is data type and sample size, not a fancier algorithm.</td></tr>
                        <tr><td>Peters et al. (2015) &mdash; first large blood transcriptomic clock<br><a href="https://doi.org/10.1038/ncomms9570" target="_blank" rel="noopener noreferrer">DOI: 10.1038/ncomms9570</a></td><td>Whole blood microarray; total n=14,983</td><td>Multiple linear regression, leave-one-cohort-out</td><td>Mean absolute difference 7.8 years; 1,497 age genes; top CD248, LRRN3</td><td>Leave-one-cohort-out is the gold-standard test we copied in v3, and CD248/LRRN3 reappear in our model.</td></tr>
                        <tr><td>Fleischer et al. (2018) &mdash; fibroblast transcriptome<br><a href="https://doi.org/10.1186/s13059-018-1599-6" target="_blank" rel="noopener noreferrer">DOI: 10.1186/s13059-018-1599-6</a></td><td>Dermal fibroblasts, RNA-seq; n=133, ages 1&ndash;94</td><td>LDA ensemble, staggered age bins</td><td>MAE 7.7 years, median error 4.0, R&sup2; 0.81; external MAE rose to 18.1</td><td>Small-n clocks collapse externally &mdash; exactly what our 9.76 &rarr; 16.78 result reproduced. Median error flatters; report MAE too.</td></tr>
                        <tr><td>Holzscheck et al. (2021) &mdash; interpretable deep learning<br><a href="https://doi.org/10.1038/s41514-021-00068-5" target="_blank" rel="noopener noreferrer">DOI: 10.1038/s41514-021-00068-5</a></td><td>Epidermal skin RNA-seq; n=887, ages 30&ndash;89</td><td>Knowledge-primed neural network (pathways)</td><td>Median absolute error 4.7 years on test set</td><td>Deep learning needs hundreds of training samples (640 here) &mdash; too much for n=106 &mdash; and interpretability can be built in.</td></tr>
                        <tr><td>D&oslash;rum et al. (2024) &mdash; blood RNA markers<br><a href="https://doi.org/10.1016/j.fsigen.2023.102976" target="_blank" rel="noopener noreferrer">DOI: 10.1016/j.fsigen.2023.102976</a></td><td>Dried blood stains (own n=117) + public whole-blood RNA-seq</td><td>Lasso marker selection</td><td>MAE 4.35 years reported, but 9.29 years on an independent test</td><td>Selecting genes on the whole dataset first leaks and flatters the score &mdash; why our candidate-gene 8.02 is leakage-flagged and selection is done inside folds.</td></tr>
                        <tr><td>Duran &amp; Tsurumi (2025) &mdash; blood model comparison<br><a href="https://doi.org/10.1007/s10522-025-10216-z" target="_blank" rel="noopener noreferrer">DOI: 10.1007/s10522-025-10216-z</a></td><td>Blood transcriptome, ages 21&ndash;90 (total n not stated in abstract)</td><td>Lasso, Elastic Net, XGBoost, LightGBM</td><td>Test r up to 0.931 (XGBoost); external r fell to 0.59 (XGBoost) / 0.65 (LightGBM)</td><td>The exact model comparison we ran, and the same external collapse &mdash; tree models overfit hardest (training r 1.000).</td></tr>
                        <tr><td>Urban et al. (2023) &mdash; Precious1GPT transformer + SHAP<br><a href="https://doi.org/10.18632/aging.204788" target="_blank" rel="noopener noreferrer">DOI: 10.18632/aging.204788</a></td><td>Methylation n=8,374 + expression n=12,453</td><td>TabTransformer + SHAP importance</td><td>Hold-out MAE: methylation 4.23, expression 6.29, combined 5.62</td><td>SHAP gene ranking for target discovery is valuable even when accuracy is modest &mdash; the framing used for our gene importance.</td></tr>
                    </tbody>
                </table></div>
                <p class="info-note">Why Elastic Net / Lasso are our main models: Horvath, Hannum and Peters all used penalised linear models, they stay interpretable through coefficients and SHAP, and they behave best at small n. Random Forest and XGBoost are comparisons. Deep learning was skipped because n=106 (and even pooled n=986) is far below the thousands those papers used. A supporting paper, Harries et al. (2011, <a href="https://doi.org/10.1111/j.1474-9726.2011.00726.x" target="_blank" rel="noopener noreferrer">DOI: 10.1111/j.1474-9726.2011.00726.x</a>), supplied part of the published 9-gene panel.</p>
            </section>
            </section>
            <section class="tab-panel" id="panel-limitations" role="tabpanel" aria-labelledby="tab-limitations" hidden>
            <section class="info-section info-limitations" id="limitations">
                <h2 class="section-title">Limitations &mdash; what this does not prove</h2>
                <ul class="info-list">
                    <li><strong>Small, unbalanced data:</strong> only two cohorts (106 vs 880 people) with different age ranges (18&ndash;62 vs 46&ndash;89) and ancestries; training on 106 extrapolates to ages the model never saw.</li>
                    <li><strong>Absolute age does not generalise yet:</strong> leave-one-cohort-out MAE (best 12.63 years) is still worse than guessing the other cohort's average age. More cohorts and a separate calibration cohort are needed; calibration fitted on the test data itself is not leak-free performance.</li>
                    <li><strong>Pooled results are easier:</strong> pooled cross-validation (SVR MAE 6.21, Elastic Net 6.66) mixes both cohorts in training and must never be quoted as external performance.</li>
                    <li><strong>No covariate adjustment:</strong> sex, blood-cell composition, smoking and batch were not adjusted for, unlike Peters et al. (2015), so part of the signal may be cell-mix differences.</li>
                    <li><strong>Final score is a ranking aid:</strong> weights are transparent but chosen by us; changing weights can change ranks. Protein AAC/DPC (89/100 sequences, classifier ROC-AUC about 0.70) and compound QSAR (57/85 verified SMILES, ROC-AUC 0.624 random / 0.561 scaffold) are modest signals, and safety/toxicity is not scored.</li>
                    <li><strong>Compounds are pending / under review:</strong> compound records are research prioritization with sources, not approved treatments, not clinical proof, and not evidence that aging can be reversed.</li>
                </ul>
            </section>
            </section>
            </div><div id="detail-view" hidden></div>
        `;
        // Charts are created lazily / resized when Dashboard tab is shown,
        // because Chart.js cannot size a canvas correctly while it is hidden.
        let histogramChart = null;
        let topGenesChartInstance = null;
        let chartsInitialized = false;
        function ensureCharts() {
            if (chartsInitialized) {
                if (histogramChart) { histogramChart.resize(); histogramChart.update(); }
                if (topGenesChartInstance) { topGenesChartInstance.resize(); topGenesChartInstance.update(); }
                return;
            }
            if (typeof Chart === "undefined") return;
        // Create histogram using gene correlation values
const correlationValues = genes
    .map(gene => Number(gene.spearman_correlation))
    .filter(value => Number.isFinite(value));

const binLabels = [
    "-0.5 to -0.4",
    "-0.4 to -0.3",
    "-0.3 to -0.2",
    "-0.2 to -0.1",
    "-0.1 to 0.0",
    "0.0 to 0.1",
    "0.1 to 0.2",
    "0.2 to 0.3",
    "0.3 to 0.4",
    "0.4 to 0.5"
];

const binCounts = new Array(10).fill(0);

correlationValues.forEach(value => {
    let binIndex = Math.floor((value + 0.5) / 0.1);

    if (value === 0.5) {
        binIndex = 9;
    }

    if (binIndex >= 0 && binIndex < 10) {
        binCounts[binIndex]++;
    }
});

console.log("Total genes in histogram:", binCounts.reduce((a, b) => a + b, 0));
const histogramCanvas = document.getElementById("correlationHistogram");

if (histogramCanvas && typeof Chart !== "undefined") {
    histogramChart = new Chart(histogramCanvas, {
        type: "bar",
        data: {
            labels: binLabels,
            datasets: [{
                label: "Number of genes",
                data: binCounts,
                backgroundColor: "#176b87",
                borderRadius: 5
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: "Spearman correlation range"
                    }
                },
                y: {
                    beginAtZero: true,
                    ticks: {
                        precision: 0
                    },
                    title: {
                        display: true,
                        text: "Number of genes"
                    }
                }
            }
        }
    });
}

// Top 10 genes by absolute Spearman correlation (horizontal bar chart)
const topGenes = genes
    .filter(gene => Number.isFinite(Number(gene.spearman_correlation)))
    .slice()
    .sort((a, b) => Math.abs(Number(b.spearman_correlation)) - Math.abs(Number(a.spearman_correlation)))
    .slice(0, 10);

const topGenesCanvas = document.getElementById("topGenesChart");

if (topGenesCanvas && typeof Chart !== "undefined") {
    topGenesChartInstance = new Chart(topGenesCanvas, {
        type: "bar",
        data: {
            labels: topGenes.map(gene => gene.symbol),
            datasets: [{
                label: "Spearman correlation",
                data: topGenes.map(gene => Number(gene.spearman_correlation)),
                backgroundColor: topGenes.map(gene =>
                    Number(gene.spearman_correlation) >= 0 ? "#16a34a" : "#e11d48"
                ),
                borderRadius: 5
            }]
        },
        options: {
            indexAxis: "y",
            responsive: true,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: context => `Spearman correlation: ${Number(context.raw).toFixed(4)}`
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: "Spearman correlation"
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: "Gene"
                    }
                }
            }
        }
    });
}
            chartsInitialized = true;
        }
                // Search genes
        const searchInput = document.getElementById("gene-search");
        const ageFilter = document.getElementById("age-filter");
        const geneSort = document.getElementById("gene-sort");
        const searchButton = document.getElementById("search-button");
        const clearButton = document.getElementById("clear-search");
        const searchMessage = document.getElementById("search-message");

        const tableBody = document.getElementById("gene-table-body");

        function displayGenes(searchTerm = "") {
           const filteredGenes = genes.filter(gene => {
    const matchesSearch = String(gene.symbol || "")
        .toLowerCase()
        .includes(searchTerm.toLowerCase());

    const association = String(gene.age_association || "").toLowerCase();

    const matchesAge =
        ageFilter.value === "all" ||
        (ageFilter.value === "increasing" && association.includes("increas")) ||
        (ageFilter.value === "decreasing" && association.includes("decreas"));

    return matchesSearch && matchesAge;
});
const sortMode = geneSort.value;

if (sortMode === "highest") {
    filteredGenes.sort((a, b) =>
        Number(b.spearman_correlation) - Number(a.spearman_correlation)
    );
} 
else if (sortMode === "lowest") {
    filteredGenes.sort((a, b) =>
        Number(a.spearman_correlation) - Number(b.spearman_correlation)
    );
}
else if (sortMode === "pvalue") {
    filteredGenes.sort((a, b) =>
        Number(a.adjusted_p_value) - Number(b.adjusted_p_value)
    );
}
else {
    filteredGenes.sort((a, b) => Number(a.rank) - Number(b.rank));
}

            tableBody.innerHTML = filteredGenes.map(gene => `
                <tr>
                    <td>${gene.rank}</td>
                    <td>
                        <button class="gene-button" data-symbol="${gene.symbol}">
                            ${gene.symbol}
                        </button>
                    </td>
                    <td>${Number(gene.spearman_correlation).toFixed(4)}</td>
                    <td>${Number(gene.adjusted_p_value).toExponential(3)}</td>
                    <td>${gene.age_association}</td>
                    <td>${gene.evidence_status}</td>
                    <td>${gene.protein_accession || "Not available"}</td>
                </tr>
            `).join("");

            searchMessage.textContent = filteredGenes.length
                ? `${filteredGenes.length} gene(s) found. Click a gene name to see its protein and compounds.`
                : "No matching genes found in the candidate gene list. Check the spelling, or clear the search.";
        }

        searchButton.addEventListener("click", () => {
            displayGenes(searchInput.value.trim());
        });

        clearButton.addEventListener("click", () => {
            searchInput.value = "";
            displayGenes();
            searchMessage.textContent = "";
        });

        searchInput.addEventListener("input", () => {
            displayGenes(searchInput.value.trim());
        });
ageFilter.addEventListener("change", () => {
    displayGenes(searchInput.value.trim());
});
geneSort.addEventListener("change", () => {
    displayGenes(searchInput.value.trim());
});

        // Tab bar now exists in the DOM: measure header + tab heights
        // so the sticky tab bar sits exactly under the sticky
        // top header box (v4), and keep watching for size changes.
        watchStickyHeaderSize();

        // ===== Tab activation (hash routing, aria, charts) =====
        const tabButtons = Array.prototype.slice.call(app.querySelectorAll(".tab-button[data-tab-target]"));
        activateTabImpl = function (name, updateHash, shouldScroll) {
            if (TAB_IDS.indexOf(name) < 0) name = "dashboard";
            // Order (v4): 1) index.html .main-header top box, visible
            // on all pages above everything (never hidden) and sticky
            // at the top while scrolling; 2) tab bar below that
            // header, sticky directly under it, also in gene detail;
            // 3) Dashboard platform hero below the tabs.
            // Choosing a tab leaves gene detail and shows that tab page.
            // The platform hero lives inside the Dashboard panel, so it
            // is visible only on Dashboard and hidden on every other tab.
            const detailViewEl = document.getElementById("detail-view");
            const mainViewEl = document.getElementById("main-view");
            if (detailViewEl && !detailViewEl.hidden) {
                detailViewEl.hidden = true;
                detailViewEl.innerHTML = "";
            }
            if (mainViewEl) mainViewEl.hidden = false;
            TAB_IDS.forEach(function (id) {
                const panel = document.getElementById("panel-" + id);
                if (panel) panel.hidden = (id !== name);
            });
            tabButtons.forEach(function (btn) {
                const active = btn.getAttribute("data-tab-target") === name;
                btn.classList.toggle("tab-button--active", active);
                btn.setAttribute("aria-selected", active ? "true" : "false");
                btn.tabIndex = active ? 0 : -1;
            });
            if (updateHash && window.location.hash !== "#" + name) {
                // pushState keeps back/forward working without an anchor jump
                if (window.history && window.history.pushState) {
                    window.history.pushState(null, "", "#" + name);
                } else {
                    window.location.hash = name;
                }
            }
            if (name === "dashboard") {
                // Wait one frame so the panel is visible before Chart.js sizes it
                if (window.requestAnimationFrame) {
                    window.requestAnimationFrame(function () { ensureCharts(); });
                } else { ensureCharts(); }
            }
            if (shouldScroll) {
                // Go to where this tab's data starts. Offset by the
                // sticky top .main-header height + sticky tab-bar
                // height + 18px so the heading is not hidden under
                // them and the order seen is top header box -> tabs
                // -> this tab's data. Re-measure first in case the
                // window was resized / rotated since the last update.
                const panel = document.getElementById("panel-" + name);
                const stickySizes = updateStickyHeaderVars();
                const navHeight = stickySizes.navHeight;
                const headerHeight = stickySizes.headerHeight;
                let targetTop = 0;
                if (panel && panel.getBoundingClientRect) {
                    targetTop = panel.getBoundingClientRect().top
                        + (window.scrollY || window.pageYOffset || 0)
                        - headerHeight - navHeight - 18;
                }
                const reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
                window.scrollTo({ top: Math.max(0, targetTop), behavior: reduceMotion ? "auto" : "smooth" });
            }
        };
        app.querySelectorAll("[data-tab-target]").forEach(function (el) {
            el.addEventListener("click", function () {
                activateTab(el.getAttribute("data-tab-target"), true, true);
            });
        });
        // Arrow-key navigation between tabs (accessibility)
        const tabList = app.querySelector(".tab-nav-inner");
        if (tabList) {
            tabList.addEventListener("keydown", function (event) {
                const idx = tabButtons.indexOf(document.activeElement);
                if (idx < 0) return;
                let next = null;
                if (event.key === "ArrowRight") next = tabButtons[(idx + 1) % tabButtons.length];
                else if (event.key === "ArrowLeft") next = tabButtons[(idx - 1 + tabButtons.length) % tabButtons.length];
                else if (event.key === "Home") next = tabButtons[0];
                else if (event.key === "End") next = tabButtons[tabButtons.length - 1];
                if (next) {
                    event.preventDefault();
                    next.focus();
                    activateTab(next.getAttribute("data-tab-target"), true, true);
                }
            });
        }
        // First open: Dashboard automatically when there is no hash.
        // An explicit shared link such as #genes is respected.
        // No scroll jump on first load.
        activateTab(tabFromHash(), false, false);
    } catch (error) {
        console.error("Dashboard error:", error);

        app.innerHTML = `
            <h1>Human Aging AI Platform</h1>
            <p>Unable to load research data.</p>
            <p>${error.message}</p>
        `;
    }// Handle gene button clicks
app.addEventListener("click", async (event) => {
    const button = event.target.closest(".gene-button");

    if (!button) return;

    const symbol = button.dataset.symbol;
    const mainView = document.getElementById("main-view");
    const detailView = document.getElementById("detail-view");
    function showDetail(html) {
        if (mainView && detailView) {
            mainView.hidden = true;
            detailView.hidden = false;
            detailView.innerHTML = html;
        } else {
            app.innerHTML = html;
        }
        window.scrollTo({ top: 0, behavior: "auto" });
    }
    function backToGeneRanking() {
        if (mainView && detailView) {
            detailView.hidden = true;
            detailView.innerHTML = "";
            mainView.hidden = false;
        }
        activateTab("genes", true, true);
    }
    function attachBackButtons() {
        app.querySelectorAll(".js-back-to-genes").forEach(function (btn) {
            btn.addEventListener("click", backToGeneRanking);
        });
    }
    showDetail(`<div class="gene-details"><button type="button" class="js-back-to-genes back-button">Back to Gene Ranking</button><p>Loading details for ${symbol}...</p></div>`);
try {
    const [response, proteinResponse] = await Promise.all([
        fetch(`/api/genes/${symbol}/aging-analysis`),
        fetch(`/api/gene-candidates/${encodeURIComponent(symbol)}/details`)
    ]);

    if (!response.ok) {
        throw new Error("Could not load gene details.");
    }

    if (!proteinResponse.ok) {
        throw new Error("Could not load protein details.");
    }

    const gene = await response.json();
    const proteinDetails = await proteinResponse.json();

    gene.original_refseq_accession = proteinDetails.original_refseq_accession;
    gene.mapped_proteins = proteinDetails.mapped_proteins;

let compoundsSection = "";

try {
    const compoundsResponse = await fetch(
        `/api/compounds/gene/${encodeURIComponent(symbol)}`
    );

    if (!compoundsResponse.ok) {
        throw new Error("Compound information is currently unavailable.");
    }

    const compoundsData = await compoundsResponse.json();
    console.log("Selected gene:", symbol);
console.log("Compounds received in gene details:", compoundsData.compounds);
   const compounds = (compoundsData.relationships || []).filter(
    compound =>
        compound.review_status === "approved" ||
        compound.review_status === "pending"
);

    compoundsSection = `
        <div class="details-card">
            <h2>Prioritized Compounds</h2>

            ${
                compounds.length
                    ? compounds.map(compound => `
                        <div class="compound-item">
                            <h3>${compound.compound_name}</h3>

                            <p><strong>Relationship:</strong>
                                ${compound.relationship_type || "Not available"}
                            </p>

                            <p><strong>Evidence type:</strong>
                                ${compound.evidence_type || "Not available"}
                            </p>

                            <p><strong>Review status:</strong>
    ${
        compound.review_status === "approved"
            ? "Approved"
                : (compound.review_status === "pending"
                    && compound.proof_level === "source_claim_unverified")
                ? "Uncertain — needs manual review"
                : compound.review_status === "pending"
                ? "Scientific evidence — under review"
                : "Not available"
    }
</p>

                            <p><strong>Evidence notes:</strong>
                                ${compound.evidence_notes || "Not available"}
                            </p>

                            <p><strong>PubMed:</strong>
    ${
        compound.pubmed_id
            ? `<a href="https://pubmed.ncbi.nlm.nih.gov/${encodeURIComponent(compound.pubmed_id)}/" target="_blank" rel="noopener noreferrer">${compound.pubmed_id}</a>`
            : "Not available"
    }
</p>

<p><strong>DOI:</strong>
    ${
        compound.doi
            ? `<a href="https://doi.org/${encodeURIComponent(compound.doi)}" target="_blank" rel="noopener noreferrer">${compound.doi}</a>`
            : "Not available"
    }
</p>

                            <p><strong>Source:</strong>
    ${
        compound.source_url
            ? `<a href="${compound.source_url}" target="_blank" rel="noopener noreferrer">Source record</a>`
            : compound.pubmed_id
            ? `<a href="https://pubmed.ncbi.nlm.nih.gov/${encodeURIComponent(compound.pubmed_id)}/" target="_blank" rel="noopener noreferrer">PubMed</a>`
            : compound.doi
            ? `<a href="https://doi.org/${encodeURIComponent(compound.doi)}" target="_blank" rel="noopener noreferrer">DOI</a>`
            : "Not available"
    }
</p>

                            <p><strong>Proof level:</strong>
                                ${compound.proof_level === "verified_from_source"
                                    ? "Verified from source"
                                    : compound.proof_level === "source_claim_unverified"
                                    ? "Source claim unverified — needs manual review"
                                    : "Not available"}
                            </p>

                            <p><strong>Aging evidence:</strong>
                                ${compound.aging_evidence || "Not available"}
                            </p>

                            <p><strong>Activity:</strong>
                                ${compound.activity_value || "Not available"}
                            </p>

                            <p><strong>Limitations:</strong>
                                ${compound.limitations_text || "Not available"}
                            </p>

                            <hr>
                        </div>
                    `).join("")
                    :"<p>No compound research is currently available for this gene.</p>"
            }

            <p><small>
    Relationships under review are preliminary research records. They do not
    establish validated protein targets, clinical effectiveness, or anti-aging benefits.
</small></p>
        </div>
    `;

} catch (compoundError) {
    console.error("Compound loading error:", compoundError);

    compoundsSection = `
        <div class="details-card">
            <h2>Prioritized Compounds</h2>
            <p>Compound information could not be loaded.</p>
        </div>
    `;
}

showDetail(`
    <div class="gene-details">
        <button type="button" class="js-back-to-genes back-button">Back to Gene Ranking</button>

        <h1>${gene.gene_symbol} - Gene Details</h1>
        <p class="details-subtitle">
            Research findings and protein information
        </p>

        <div class="details-card">
            <h2>Gene Information</h2>
            <p><strong>Gene name:</strong> ${gene.gene_name || "Not available"}</p>
            <p><strong>Gene description:</strong> ${gene.definition || "Not available"}</p>
            <p><strong>Organism:</strong> ${gene.organism || "Not available"}</p>
        </div>

        <div class="details-card">
            <h2>Age-Related Analysis</h2>
            <p><strong>Correlation:</strong> ${Number(gene.spearman_correlation).toFixed(4)}</p>

<div class="correlation-bar">
    <div class="correlation-center"></div>
    <div class="correlation-value"
     style="
        width: ${Math.abs(Number(gene.spearman_correlation)) * 50}%;
        left: ${Number(gene.spearman_correlation) >= 0 ? '50%' : (50 - Math.abs(Number(gene.spearman_correlation)) * 50) + '%'};
        background: ${Number(gene.spearman_correlation) >= 0 ? '#176b87' : '#d97757'};
     ">
</div>
</div>

<p>
    ${Number(gene.spearman_correlation) >= 0
        ? "Positive correlation"
        : "Negative correlation"}
</p>
            <p><strong>Adjusted p-value:</strong> ${Number(gene.adjusted_p_value).toExponential(3)}</p>
            <p><strong>Age association:</strong> ${gene.age_association || "Not available"}</p>
            <p><strong>Significance:</strong> ${gene.significance || "Not available"}</p>
        </div>
<div class="details-card">
    <h2>Research Interpretation</h2>

    <p>
        This gene shows a
        <strong>
            ${Number(gene.spearman_correlation) >= 0
                ? "positive"
                : "negative"}
            association
        </strong>
        with age.
    </p>

    <p>
        The correlation value is
        ${Number(gene.spearman_correlation).toFixed(4)}.
        This describes the direction and strength of the observed relationship.
    </p>

    <p>
        The adjusted p-value is
        ${Number(gene.adjusted_p_value).toExponential(3)}.
        It provides statistical evidence for the observed association.
    </p>

    <p>
        <strong>Note:</strong> This association does not prove that the gene causes aging.
    </p>
</div>
   <div class="details-card">
    <h2>Protein Information</h2>

    <p>
        <strong>Original RefSeq accession:</strong>
        ${gene.original_refseq_accession || gene.protein_accession || "Not available"}
    </p>

    ${
        gene.mapped_proteins && gene.mapped_proteins.length > 0
        ? gene.mapped_proteins.map(protein => `
            <div>
                <p>
                    <strong>UniProt accession:</strong>
                    <a href="${protein.source_url && !protein.source_url.includes('rest.uniprot.org') ? protein.source_url : `https://www.uniprot.org/uniprotkb/${protein.accession}/entry`}" target="_blank" rel="noopener noreferrer">
                        ${protein.accession}
                    </a>
                </p>

                <p><strong>Protein name:</strong>
                    ${protein.protein_name || "Not available"}
                </p>

                ${protein.sequence_length
                    ? `<p><strong>Sequence length:</strong>
                    ${protein.sequence_length} amino acids
                </p>`
                    : ""}

                ${protein.relationship_type
                    ? `<p><strong>Relationship:</strong>
                    ${protein.relationship_type}
                </p>`
                    : ""}
            </div>
        `).join("")
        : "<p>No mapped protein available.</p>"
    }
</div>

        ${finalGeneHtml(symbol)}

        ${compoundsSection}

        <button type="button" class="js-back-to-genes back-button">Back to Gene Ranking</button>

    </div>
`);
attachBackButtons();
 } catch (error) {
        showDetail(`<div class="gene-details"><button type="button" class="js-back-to-genes back-button">Back to Gene Ranking</button><p>Error: ${error.message}</p></div>`);
        attachBackButtons();
    }
});
});
