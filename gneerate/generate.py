import pandas as pd
import random
from datetime import datetime, timedelta

# --------------------------------------------------
# Configuration
# --------------------------------------------------

NUM_RECORDS = 1500

categories = {
    "Crop": [
        "Plant Nutrition",
        "Pest Management",
        "Disease Management",
        "Weed Management",
        "Land Preparation",
        "Seed Selection",
        "Planting",
        "Irrigation",
        "Harvesting",
        "Post-Harvest Handling",
        "Storage",
        "Climate Smart Agriculture",
        "Soil Fertility",
        "Crop Rotation",
        "Mulching"
    ],
    "Livestock": [
        "Animal Nutrition",
        "Disease Control",
        "Breeding",
        "Housing",
        "Biosecurity",
        "Vaccination",
        "Pasture Management",
        "Reproduction",
        "Animal Welfare",
        "Milk Production"
    ]
}

enterprises = {
    "Maize": "Zea mays",
    "Beans": "Phaseolus vulgaris",
    "Rice": "Oryza sativa",
    "Cassava": "Manihot esculenta",
    "Sweet Potato": "Ipomoea batatas",
    "Irish Potato": "Solanum tuberosum",
    "Groundnut": "Arachis hypogaea",
    "Soybean": "Glycine max",
    "Sorghum": "Sorghum bicolor",
    "Millet": "Pennisetum glaucum",
    "Banana": "Musa spp.",
    "Coffee": "Coffea arabica",
    "Tea": "Camellia sinensis",
    "Tomato": "Solanum lycopersicum",
    "Onion": "Allium cepa",
    "Cabbage": "Brassica oleracea",
    "Carrot": "Daucus carota",
    "Pepper": "Capsicum annuum",
    "Eggplant": "Solanum melongena",
    "Cucumber": "Cucumis sativus",
    "Pumpkin": "Cucurbita maxima",
    "Watermelon": "Citrullus lanatus",
    "Mango": "Mangifera indica",
    "Orange": "Citrus sinensis",
    "Avocado": "Persea americana",
    "Pineapple": "Ananas comosus",
    "Passion Fruit": "Passiflora edulis",
    "Cotton": "Gossypium hirsutum",
    "Sunflower": "Helianthus annuus",
    "Sesame": "Sesamum indicum",
    "Cocoa": "Theobroma cacao",
    "Vanilla": "Vanilla planifolia",
    "Sugarcane": "Saccharum officinarum",
    "Chicken": "Gallus gallus domesticus",
    "Dairy Cattle": "Bos taurus",
    "Beef Cattle": "Bos indicus",
    "Goat": "Capra hircus",
    "Sheep": "Ovis aries",
    "Pig": "Sus scrofa domesticus",
    "Rabbit": "Oryctolagus cuniculus",
    "Fish": "Oreochromis niloticus",
    "Bee": "Apis mellifera"
}

regions = [
    "Central Uganda",
    "Eastern Uganda",
    "Northern Uganda",
    "Western Uganda",
    "Karamoja",
    "Lake Victoria Basin",
    "Highland Areas",
    "Dry Cattle Corridor"
]

seasons = [
    "Season A",
    "Season B",
    "Rainy Season",
    "Dry Season",
    "Growing Season",
    "All Year"
]

difficulty = [
    "Beginner",
    "Intermediate",
    "Advanced"
]

actions = [
    "Managing",
    "Preventing",
    "Identifying",
    "Controlling",
    "Reducing",
    "Improving",
    "Optimizing",
    "Monitoring",
    "Diagnosing",
    "Enhancing"
]

problems = [
    "Nitrogen Deficiency",
    "Leaf Spot",
    "Root Rot",
    "Aphid Infestation",
    "Stem Borer Damage",
    "Water Stress",
    "Poor Germination",
    "Low Yield",
    "Soil Acidity",
    "Nutrient Imbalance",
    "Fungal Infection",
    "Bacterial Wilt",
    "Viral Disease",
    "Weed Competition",
    "Storage Losses",
    "Heat Stress",
    "Drought Management",
    "Pest Monitoring",
    "Disease Prevention",
    "Harvest Timing"
]

summary_templates = [
    "{} in {} can significantly reduce productivity. Farmers should regularly monitor symptoms, apply recommended management practices, and follow integrated agricultural guidelines to improve yields and reduce losses.",

    "{} affecting {} should be identified early. Timely intervention using approved agricultural practices helps minimize damage while improving crop or animal productivity.",

    "{} is commonly observed in {} under unfavorable environmental conditions. Proper monitoring, preventive measures, and timely treatment contribute to healthier production systems.",

    "Effective management of {} in {} requires routine field inspections, good agricultural practices, and appropriate input application to achieve sustainable production.",

    "{} can affect the quality and productivity of {}. Farmers are advised to follow recommended extension guidelines, maintain field hygiene, and monitor conditions throughout the production cycle."
]

start_date = datetime(2026, 1, 1)

rows = []

for i in range(1, NUM_RECORDS + 1):

    enterprise = random.choice(list(enterprises.keys()))
    scientific = enterprises[enterprise]

    if enterprise in [
        "Chicken",
        "Dairy Cattle",
        "Beef Cattle",
        "Goat",
        "Sheep",
        "Pig",
        "Rabbit",
        "Fish",
        "Bee"
    ]:
        category = "Livestock"
    else:
        category = "Crop"

    subcategory = random.choice(categories[category])

    action = random.choice(actions)
    problem = random.choice(problems)

    title = f"{action} {problem} in {enterprise}"

    summary = random.choice(summary_templates).format(problem, enterprise)

    knowledge_id = f"KB-{category.upper()}-{i:04d}"

    review_date = (
        start_date +
        timedelta(days=random.randint(0, 210))
    ).strftime("%Y-%m-%d")

    rows.append({
        "Knowledge ID": knowledge_id,
        "Title": title,
        "Category": category,
        "Subcategory": subcategory,
        "Applicable Enterprise": enterprise,
        "Scientific Name": scientific,
        "Summary": summary,
        "Applicable Region": random.choice(regions),
        "Suitable Season": random.choice(seasons),
        "Difficulty Level": random.choice(difficulty),
        "Last Reviewed": review_date
    })

df = pd.DataFrame(rows)

df.to_csv(
    "knowledge_base_dataset.csv",
    index=False,
    encoding="utf-8"
)

print("Done!")
print(f"Generated {len(df)} records.")
print("Saved as knowledge_base_dataset.csv")