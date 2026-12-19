"""Disease information database for all 15 AgroVision AI model classes.

Class keys match ``models/class_names.json`` exactly. Guidance is limited to
general, safe, non-prescriptive agricultural information. Users should confirm
suspected diseases with a qualified local agricultural expert before applying
any chemical or biological treatments.
"""

from typing import Dict, List, TypedDict


class DiseaseInfo(TypedDict):
    crop: str
    disease: str
    healthy: bool
    symptoms: List[str]
    causes: List[str]
    prevention: List[str]
    recommendations: List[str]


DISEASE_INFO: Dict[str, DiseaseInfo] = {
    "Pepper__bell___Bacterial_spot": {
        "crop": "Bell Pepper",
        "disease": "Bacterial Spot",
        "healthy": False,
        "symptoms": [
            "Small, water-soaked spots on leaves that turn dark brown or black",
            "Spots may have a yellow halo around the edges",
            "Severely affected leaves can turn yellow and drop prematurely",
            "Raised, scabby, or rough spots may appear on fruit",
        ],
        "causes": [
            "Bacterial infection caused by Xanthomonas species",
            "Warm, humid, and wet weather conditions favor spread",
            "Splashing water from rain or overhead irrigation spreads bacteria between plants",
            "Can be introduced through contaminated seeds, transplants, or crop debris",
        ],
        "prevention": [
            "Use certified disease-free seeds and healthy transplants",
            "Avoid overhead watering and work in fields when foliage is dry",
            "Maintain adequate plant spacing for good airflow",
            "Remove and safely dispose of infected plant debris after harvest",
            "Practice crop rotation with non-host crops",
        ],
        "recommendations": [
            "Inspect neighboring pepper and tomato plants for similar spots",
            "Isolate severely affected plants to limit further spread",
            "Sanitize gardening tools and wash hands after handling symptomatic plants",
            "Consult a local agricultural extension officer to confirm the diagnosis before choosing any treatment",
        ],
    },
    "Pepper__bell___healthy": {
        "crop": "Bell Pepper",
        "disease": "Healthy",
        "healthy": True,
        "symptoms": [
            "No obvious signs of foliar disease detected in the image",
            "Leaves appear generally uniform in color without visible lesions or spots",
        ],
        "causes": [
            "Plant appears healthy under the conditions visible in the uploaded image",
        ],
        "prevention": [
            "Continue regular watering at the soil level without unnecessarily wetting foliage",
            "Maintain balanced soil nutrition and good drainage",
            "Ensure adequate spacing and sunlight for vigorous growth",
            "Keep the area free of weeds and fallen plant debris",
        ],
        "recommendations": [
            "Continue routine monitoring of leaf undersides, stems, and developing fruit",
            "Remember that early infections or root issues may not be visible in a single leaf photo",
            "Record periodic scans to track crop health over the growing season",
        ],
    },
    "Potato___Early_blight": {
        "crop": "Potato",
        "disease": "Early Blight",
        "healthy": False,
        "symptoms": [
            "Small, dark brown circular spots on older, lower leaves",
            "Larger spots often develop concentric rings forming a target-like pattern",
            "Yellowing of leaf tissue surrounding the lesions",
            "Affected leaves may dry out, wither, and drop over time",
        ],
        "causes": [
            "Fungal infection caused by Alternaria solani",
            "Favored by warm temperatures, high humidity, and alternating wet and dry periods",
            "Stressed, nutrient-deficient, or aging plants are generally more susceptible",
            "Spores survive in infected crop debris and soil between seasons",
        ],
        "prevention": [
            "Remove and dispose of infected crop debris after harvest",
            "Practice crop rotation away from potatoes and tomatoes for multiple seasons",
            "Use certified, disease-free seed tubers",
            "Maintain balanced fertilization and avoid water stress",
            "Water at the base of plants to reduce prolonged leaf wetness",
        ],
        "recommendations": [
            "Monitor lower canopy leaves regularly, especially during warm, damp weather",
            "Prune heavily affected lower leaves if practical to improve airflow",
            "Avoid working in the crop while leaves are wet",
            "Seek confirmation from a local agricultural specialist before applying any plant protection product",
        ],
    },
    "Potato___Late_blight": {
        "crop": "Potato",
        "disease": "Late Blight",
        "healthy": False,
        "symptoms": [
            "Dark green to brown, irregular, water-soaked patches on leaves",
            "Lesions often start near leaf tips or edges and expand rapidly in humid weather",
            "Fine white, fuzzy growth may appear on the underside of leaves in moist conditions",
            "Stems and tubers can also develop dark, firm rot in severe cases",
        ],
        "causes": [
            "Oomycete (water mold) infection caused by Phytophthora infestans",
            "Thrives in cool, wet, and humid weather with prolonged leaf wetness",
            "Spreads rapidly through airborne spores and splashing rain",
            "Can survive in infected seed tubers, cull piles, and volunteer potato plants",
        ],
        "prevention": [
            "Plant certified disease-free seed tubers and destroy volunteer plants",
            "Avoid excessive overhead irrigation and ensure good field drainage",
            "Space plants properly to encourage rapid drying and airflow",
            "Monitor weather conditions closely during cool, rainy, or foggy periods",
            "Dispose of infected plant material away from healthy crops and compost piles",
        ],
        "recommendations": [
            "Act promptly to inspect surrounding potato and tomato plants, as late blight can spread quickly",
            "Avoid moving soil or plant material from affected rows to healthy areas",
            "Contact a local agricultural extension service promptly for field confirmation and locally approved management guidance",
        ],
    },
    "Potato___healthy": {
        "crop": "Potato",
        "disease": "Healthy",
        "healthy": True,
        "symptoms": [
            "No obvious signs of foliar disease detected in the image",
            "Leaf surface appears free of noticeable dark lesions, spots, or yellowing",
        ],
        "causes": [
            "Plant appears healthy under the conditions visible in the uploaded image",
        ],
        "prevention": [
            "Maintain consistent, soil-level irrigation without overwatering",
            "Ensure well-drained soil and proper hilling around developing tubers",
            "Practice crop rotation and keep the field clear of volunteer plants",
            "Inspect foliage regularly during cool or humid weather",
        ],
        "recommendations": [
            "Continue routine checks on both upper and lower leaves for early signs of stress or blight",
            "Note that tuber, root, and stem conditions cannot be assessed from a single leaf image",
            "Keep scan records to monitor crop condition throughout the season",
        ],
    },
    "Tomato_Bacterial_spot": {
        "crop": "Tomato",
        "disease": "Bacterial Spot",
        "healthy": False,
        "symptoms": [
            "Small, dark brown to black water-soaked spots on leaves",
            "Spots may appear greasy and are sometimes surrounded by a yellow halo",
            "Heavy infection causes leaves to turn yellow, scorch, and drop",
            "Small, raised, scabby lesions may develop on green fruit",
        ],
        "causes": [
            "Bacterial infection caused by Xanthomonas species",
            "Spread by splashing rain, overhead irrigation, tools, and handling wet plants",
            "Warm, humid, and rainy weather accelerates disease development",
            "Can be carried on infested seeds, transplants, or leftover plant residue",
        ],
        "prevention": [
            "Start with certified disease-free seeds and healthy transplants",
            "Use drip or furrow irrigation instead of overhead watering",
            "Maintain wide plant spacing to improve air circulation",
            "Remove infected plant debris promptly and rotate away from tomato and pepper crops",
        ],
        "recommendations": [
            "Avoid pruning, staking, or harvesting when foliage is wet",
            "Clean and disinfect tools between plants or rows",
            "Monitor nearby tomato and bell pepper plants closely",
            "Confirm with a local agricultural expert before considering any bactericide or other treatment",
        ],
    },
    "Tomato_Early_blight": {
        "crop": "Tomato",
        "disease": "Early Blight",
        "healthy": False,
        "symptoms": [
            "Brown to dark spots with concentric rings on older leaves",
            "Yellowing around affected leaf lesions",
            "Leaves may gradually turn brown, dry up, and fall off",
            "Dark sunken spots can occasionally appear on stems or fruit near the stem",
        ],
        "causes": [
            "Fungal infection caused by Alternaria solani",
            "Favored by warm temperatures, heavy dew, and humid conditions",
            "Spores persist in crop debris and soil and splash onto lower leaves",
            "Weak or nutrient-stressed plants are more easily affected",
        ],
        "prevention": [
            "Remove infected plant debris and avoid composting diseased foliage",
            "Avoid wetting leaves during irrigation and use mulch to reduce soil splash",
            "Maintain good plant spacing, staking, and airflow",
            "Rotate crops with non-solanaceous plants where practical",
        ],
        "recommendations": [
            "Inspect lower leaves first, as symptoms typically begin near the base of the plant",
            "Maintain balanced watering and soil nutrition to reduce plant stress",
            "Consult a local agricultural extension officer to confirm the issue before choosing any treatment",
        ],
    },
    "Tomato_Late_blight": {
        "crop": "Tomato",
        "disease": "Late Blight",
        "healthy": False,
        "symptoms": [
            "Large, dark, irregular water-soaked patches on leaves",
            "Rapid browning, shriveling, and collapse of affected foliage",
            "White, downy fungal-like growth may appear on leaf undersides in humid conditions",
            "Dark, greasy-looking lesions may appear on stems and firm brown patches on fruit",
        ],
        "causes": [
            "Oomycete infection caused by Phytophthora infestans",
            "Favored by cool, damp, foggy, or rainy weather",
            "Spreads rapidly through wind-borne spores and splashing water",
            "Can spread between nearby tomato and potato crops",
        ],
        "prevention": [
            "Monitor plants frequently during cool, wet, and humid periods",
            "Remove and safely dispose of severely affected plant material",
            "Avoid prolonged leaf wetness by watering at the soil level early in the day",
            "Maintain good spacing and airflow around plants",
        ],
        "recommendations": [
            "Inspect all nearby tomato and potato plants immediately for similar lesions",
            "Limit movement of tools and clothing from affected areas to healthy beds",
            "Seek prompt local agricultural guidance to confirm late blight and discuss approved local management options",
        ],
    },
    "Tomato_Leaf_Mold": {
        "crop": "Tomato",
        "disease": "Leaf Mold",
        "healthy": False,
        "symptoms": [
            "Pale green or yellowish spots on the upper surface of older leaves",
            "Olive-green to grayish-brown velvety mold growth on the corresponding underside",
            "Affected leaves may curl, wither, and drop prematurely",
            "Most common in high-humidity environments such as greenhouses or dense canopies",
        ],
        "causes": [
            "Fungal infection caused by Passalora fulva (formerly Fulvia fulva)",
            "Strongly favored by high relative humidity and poor air circulation",
            "Warm, stagnant conditions allow spores to multiply and spread quickly",
            "Can persist on crop residue and greenhouse structures",
        ],
        "prevention": [
            "Improve ventilation and airflow, especially in protected cultivation or polyhouses",
            "Water at the base of plants and avoid wetting foliage late in the day",
            "Maintain proper plant spacing and prune excess lower foliage for airflow",
            "Remove infected leaves and sanitize structures after the growing season",
        ],
        "recommendations": [
            "Check the undersides of lower leaves where mold growth typically appears first",
            "Reduce indoor humidity through venting or airflow management where applicable",
            "Consult a local agricultural expert for confirmation and region-specific recommendations",
        ],
    },
    "Tomato_Septoria_leaf_spot": {
        "crop": "Tomato",
        "disease": "Septoria Leaf Spot",
        "healthy": False,
        "symptoms": [
            "Numerous small, circular spots with dark brown borders and lighter gray or tan centers",
            "Tiny dark specks may be visible in the center of older spots",
            "Usually appears first on lower, older leaves after fruit set",
            "Heavily spotted leaves turn yellow, dry out, and drop early",
        ],
        "causes": [
            "Fungal infection caused by Septoria lycopersici",
            "Survives on infected tomato debris and certain related weeds",
            "Spread by splashing rain, overhead watering, and contact with wet foliage",
            "Warm, wet, and humid conditions favor rapid spread",
        ],
        "prevention": [
            "Remove and dispose of fallen or infected leaves and post-harvest debris",
            "Apply mulch around plants to minimize soil splash onto lower leaves",
            "Use base or drip irrigation instead of overhead sprinklers",
            "Practice crop rotation and control related weeds near the field",
        ],
        "recommendations": [
            "Inspect lower canopy leaves regularly and remove heavily spotted foliage carefully",
            "Avoid working in the field when leaves are wet",
            "Confirm the diagnosis with a local agricultural specialist before choosing any treatment",
        ],
    },
    "Tomato_Spider_mites_Two_spotted_spider_mite": {
        "crop": "Tomato",
        "disease": "Two-Spotted Spider Mite",
        "healthy": False,
        "symptoms": [
            "Tiny yellow or pale speckles (stippling) scattered across upper leaf surfaces",
            "Leaves may gradually turn bronzed, dull yellow, or dry and crispy",
            "Fine, silky webbing may be visible on leaf undersides and between stems",
            "Very small moving mites can sometimes be seen under close inspection with a hand lens",
        ],
        "causes": [
            "Pest infestation caused by the two-spotted spider mite (Tetranychus urticae)",
            "Thrives in hot, dry, and dusty weather conditions",
            "Mites feed on plant sap by piercing cells on the undersides of leaves",
            "Populations can build up rapidly when beneficial predators are scarce",
        ],
        "prevention": [
            "Monitor the undersides of leaves regularly, especially during hot and dry spells",
            "Keep plants adequately watered to reduce drought stress",
            "Manage dust around fields and remove heavily infested weeds",
            "Encourage natural beneficial insects by avoiding unnecessary broad-spectrum sprays",
        ],
        "recommendations": [
            "Confirm the presence of mites or fine webbing on leaf undersides using a magnifying lens",
            "Check adjacent plants and isolate heavily infested foliage if practical",
            "Consult a local agricultural extension officer for safe, locally recommended pest management options",
        ],
    },
    "Tomato__Target_Spot": {
        "crop": "Tomato",
        "disease": "Target Spot",
        "healthy": False,
        "symptoms": [
            "Small, dark brown spots that enlarge into circular lesions with faint concentric rings",
            "Older lesions often have light brown centers and darker borders",
            "Yellowing may develop around spots, leading to leaf blight and premature drop",
            "Sunken brown lesions can also occur on stems and fruit under severe conditions",
        ],
        "causes": [
            "Fungal infection caused by Corynespora cassiicola",
            "Favored by warm temperatures, high humidity, and prolonged leaf wetness",
            "Spores spread via wind, rain splash, and movement through wet foliage",
            "Survives on infected plant debris and alternative host plants",
        ],
        "prevention": [
            "Maintain adequate plant spacing and pruning for good airflow",
            "Avoid overhead irrigation and prolonged leaf wetness",
            "Remove and dispose of infected crop residue after harvest",
            "Practice crop rotation where practical",
        ],
        "recommendations": [
            "Target spot can resemble early blight; examine leaves closely and monitor progression",
            "Inspect both older leaves and developing fruit for lesions",
            "Seek confirmation from a local agricultural specialist before starting any treatment",
        ],
    },
    "Tomato__Tomato_YellowLeaf__Curl_Virus": {
        "crop": "Tomato",
        "disease": "Tomato Yellow Leaf Curl Virus (TYLCV)",
        "healthy": False,
        "symptoms": [
            "Upward curling and cupping of younger leaves",
            "Yellowing along leaf margins and between veins",
            "Leaves often become smaller, thickened, and crinkled",
            "Stunted plant growth and reduced flowering or fruit set",
        ],
        "causes": [
            "Viral infection caused by Tomato yellow leaf curl virus",
            "Transmitted primarily by whiteflies (Bemisia tabaci) feeding on plants",
            "Cannot be spread directly by typical handling or soil alone, but spreads rapidly where whiteflies are abundant",
            "Warm, dry conditions can encourage whitefly buildup",
        ],
        "prevention": [
            "Use healthy, virus-free transplants and screen nurseries when possible",
            "Monitor plants regularly for whiteflies on the undersides of leaves",
            "Keep fields free of weeds that can host whiteflies or the virus",
            "Remove and safely dispose of severely symptomatic plants early to reduce the virus source",
        ],
        "recommendations": [
            "Viral diseases cannot be cured once a plant is infected, so early detection and prevention of spread are important",
            "Inspect neighboring plants for curling, yellowing, and whitefly presence",
            "Consult a local agricultural extension officer about resistant varieties and safe whitefly management strategies",
        ],
    },
    "Tomato__Tomato_mosaic_virus": {
        "crop": "Tomato",
        "disease": "Tomato Mosaic Virus (ToMV)",
        "healthy": False,
        "symptoms": [
            "Mottled light and dark green mosaic pattern on leaves",
            "Leaves may appear slightly distorted, curled, or narrower than normal",
            "Stunted growth or uneven ripening of fruit in some cases",
            "Symptoms can vary widely depending on temperature, plant age, and variety",
        ],
        "causes": [
            "Viral infection caused by Tomato mosaic virus",
            "Highly persistent and easily spread mechanically by hands, tools, and clothing",
            "Can be transmitted through contaminated seeds, plant debris, and soil",
            "Spreads quickly during pruning, tying, or transplanting if hygiene is poor",
        ],
        "prevention": [
            "Use certified disease-free seeds and resistant tomato varieties where available",
            "Wash hands and sanitize pruning tools thoroughly between plants",
            "Avoid touching healthy plants after handling symptomatic ones",
            "Remove and safely dispose of infected plants and avoid composting them",
        ],
        "recommendations": [
            "Because there is no cure for viral infections in plants, focus on sanitation and preventing spread",
            "Check other seedlings and mature plants for mottled or distorted leaves",
            "Confirm suspected viral symptoms with a local agricultural specialist or plant clinic",
        ],
    },
    "Tomato_healthy": {
        "crop": "Tomato",
        "disease": "Healthy",
        "healthy": True,
        "symptoms": [
            "No obvious signs of foliar disease detected in the image",
            "Leaves appear generally green and free from visible spots, curling, or heavy discoloration",
        ],
        "causes": [
            "Plant appears healthy under the conditions visible in the uploaded image",
        ],
        "prevention": [
            "Maintain balanced soil-level watering and avoid wetting foliage unnecessarily",
            "Provide good spacing, support, and airflow around the canopy",
            "Keep the field free of weeds and fallen debris",
            "Practice regular crop rotation and balanced nutrition",
        ],
        "recommendations": [
            "Continue routine visual checks of lower leaves, leaf undersides, stems, and fruit",
            "Remember that early-stage issues, pests, or root problems may not appear in a single leaf photo",
            "Log periodic scans to track plant health over time",
        ],
    },
}


def is_healthy_class(class_name: str) -> bool:
    """Return True if the predicted class represents a healthy leaf."""
    if class_name in DISEASE_INFO:
        return DISEASE_INFO[class_name]["healthy"]
    return "healthy" in class_name.lower()


def get_all_class_names() -> List[str]:
    """Return all supported model class keys."""
    return list(DISEASE_INFO.keys())


def get_disease_info(class_name: str) -> Dict:
    """Look up safe, structured disease information for a model class name.

    If ``class_name`` is not recognized, returns safe general guidance rather
    than guessing or displaying potentially incorrect disease details.
    """
    if class_name in DISEASE_INFO:
        info = DISEASE_INFO[class_name]
        return {
            "crop": info["crop"],
            "disease": info["disease"],
            "healthy": info["healthy"],
            "symptoms": list(info["symptoms"]),
            "causes": list(info["causes"]),
            "prevention": list(info["prevention"]),
            "recommendations": list(info["recommendations"]),
            "is_known": True,
        }

    return {
        "crop": "Unknown Crop",
        "disease": "Unrecognized Class",
        "healthy": False,
        "symptoms": [
            "This prediction class is not listed in the verified AgroVision AI disease database.",
            "Carefully inspect the leaf and the whole plant for spots, discoloration, wilting, webbing, or curling.",
        ],
        "causes": [
            "The uploaded image may be outside the 15 supported classes, or the class label does not match the database.",
        ],
        "prevention": [
            "Monitor the crop regularly for spreading symptoms.",
            "Avoid overhead watering and maintain good airflow around plants.",
            "Keep tools clean and maintain good field hygiene.",
        ],
        "recommendations": [
            "Do not apply any treatment based solely on an unrecognized prediction.",
            "Retake a clear, well-lit photo of a single leaf and seek confirmation from a local agricultural expert.",
        ],
        "is_known": False,
    }
