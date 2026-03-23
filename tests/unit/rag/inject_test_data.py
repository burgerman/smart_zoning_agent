import os
from app.rag.vector_store import ZoningRAGStore

def inject_mock_adu_data():
    store = ZoningRAGStore()
    
    # Mock data for ADU in Waterloo
    municipality = "City of Waterloo"
    province = "Ontario"
    source_url = "https://www.waterloo.ca/media/ybpnbhdm/zoning-by-law-2018-050.pdf"
    
    ids = ["waterloo_permitted_housing_adu_mock"]
    docs = [
        f"Municipality: {municipality}\n"
        "Zone: Residential Zones (R1, R2)\n"
        "Policy: permitted_housing\n"
        "Restriction: ADU (Additional Residential Units)\n"
        "Value: Permitted up to 2 units per lot in detached houses\n"
        "Context: Additional residential units are permitted in accordance with Section 3.1.2 of the By-law."
    ]
    metadatas = [{
        "municipality": municipality,
        "province": province,
        "policy_type": "permitted_housing",
        "geographic_area": "Residential",
        "housing_restriction": "ADU",
        "source_url": source_url
    }]
    
    print(f"Injecting mock ADU rule for {municipality}...")
    store.upsert_rules(province=province, ids=ids, docs=docs, metadatas=metadatas)
    print("Injection complete.")

if __name__ == "__main__":
    inject_mock_adu_data()
