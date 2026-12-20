"""Centralized English and Tamil translation utilities for AgroVision AI.

All UI strings and dynamic disease-information translations are stored here
as static UTF-8 dictionaries—no runtime machine translation is used.
Model class names remain unchanged internally; only display labels are
translated.
"""

from typing import Dict, List

DEFAULT_LANGUAGE = "English"
SUPPORTED_LANGUAGES = ["English", "தமிழ்"]


UI_TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "English": {
        # General / Header / Sidebar
        "app_subtitle": "Your intelligent farming assistant",
        "sidebar_tagline": "Smart Agriculture Platform",
        "language_label": "Language / மொழி",
        "navigation_label": "Navigation",
        "nav_dashboard": "Dashboard",
        "nav_detection": "Disease Detection",
        "nav_history": "Scan History",
        "nav_about": "About",
        "welcome_title": "Welcome to {app_name}",
        "footer_text": "{app_name} | Version {version} | Smart Agriculture Platform",
        # Dashboard
        "dashboard_heading": "Agriculture Dashboard",
        "metric_total_scans": "Total Scans",
        "metric_healthy_crops": "Healthy Crops",
        "metric_diseased_crops": "Diseased Crops",
        "metric_avg_confidence": "Avg. Confidence",
        "dashboard_filters_heading": "Filters",
        "filter_date_range": "Date Range",
        "filter_crop_type": "Crop Type",
        "filter_health_status": "Health Status",
        "filter_all": "All",
        "filter_healthy_only": "Healthy",
        "filter_diseased_only": "Diseased",
        "chart_disease_dist_title": "Disease Distribution",
        "chart_disease_dist_x": "Disease / Condition",
        "chart_disease_dist_y": "Number of Scans",
        "chart_crop_dist_title": "Crop Distribution",
        "chart_health_status_title": "Healthy vs Diseased",
        "chart_scan_activity_title": "Scan Activity Over Time",
        "chart_scan_activity_x": "Date",
        "chart_scan_activity_y": "Scans",
        "dashboard_empty_title": "No scans recorded yet",
        "dashboard_empty_body": (
            "Your analytics dashboard will populate automatically after your first scan. "
            "Go to Disease Detection in the sidebar to upload a leaf image."
        ),
        "dashboard_filter_empty": "No scans match the selected filters. Adjust or reset the filters to view results.",
        "recent_scan_crop": "Crop",
        "recent_scan_disease": "Prediction",
        "recent_scan_confidence": "Confidence",
        "recent_scan_time": "Date & Time",
        "recent_scan_status": "Status",
        "dashboard_welcome_heading": "Welcome to AgroVision AI",
        "dashboard_welcome_body": (
            "Use artificial intelligence to screen crop leaf images "
            "for possible diseases and access general farming guidance."
        ),
        "dashboard_cta_info": "Select Disease Detection from the sidebar to analyze a leaf.",
        "recent_scans_heading": "Recent Scans",
        "confidence_suffix": "{confidence:.2f}% confidence",
        "status_healthy_badge": "Healthy",
        "status_disease_badge": "Possible Disease",
        # Disease Detection
        "detection_heading": "AI Crop Disease Detection",
        "detection_intro": "Upload a crop leaf image to identify a possible disease.",
        "upload_label": "Choose a leaf image",
        "upload_help": "Upload a clear, well-lit JPG, JPEG, or PNG photo of a single crop leaf.",
        "uploaded_caption": "Uploaded crop leaf",
        "detect_button": "Detect Disease",
        "analyzing_spinner": "AI is analyzing your crop image...",
        "result_heading": "AI Analysis Result",
        "result_healthy_status": "Healthy leaf prediction",
        "result_disease_status": "Possible crop disease detected",
        "confidence_label": "Prediction Confidence",
        "low_confidence_warning": (
            "Low confidence score: This prediction may be unreliable. "
            "Try a clearer, well-lit photo of a single leaf and seek confirmation from a local agricultural expert."
        ),
        "medium_confidence_warning": (
            "Moderate confidence score: There is some uncertainty in this prediction. "
            "Review the Top-3 predictions below and confirm with a local agricultural expert."
        ),
        "high_confidence_info": (
            "Leading prediction shown below. Note: A high model score is not proof of a correct diagnosis—"
            "always confirm with a local agricultural expert before taking action."
        ),
        "error_empty_file": "The uploaded file is empty. Please choose a valid JPG, JPEG, or PNG leaf image.",
        "error_invalid_extension": "Unsupported file type. Please upload a JPG, JPEG, or PNG image.",
        "error_invalid_format": "The uploaded file is not a valid JPEG or PNG image.",
        "error_file_too_large": "File is too large ({size_mb:.1f} MB). Maximum allowed size is {max_mb} MB.",
        "error_corrupted_image": "This image could not be decoded or appears corrupted. Please upload another clear leaf photo.",
        "error_non_leaf_image": "Invalid image. Please upload a clear image of a crop or plant leaf for disease detection.",
        "warning_uncertain_leaf": (
            "Uncertain image: The screening model could not confirm whether this photo shows a crop leaf. "
            "Please upload a clearer, closer photo of a single plant leaf."
        ),
        "info_whole_plant_detected": (
            "Plant image detected. For more accurate disease identification, "
            "upload a clear close-up image of an affected leaf."
        ),
        "screening_status_whole_plant": "Whole plant detected ({score:.1f}%)",
        "proceed_whole_plant_button": "Run Preliminary Screening Anyway",
        "error_screening_unavailable": (
            "Leaf screening validation model is currently unavailable. "
            "Please ensure models/leaf_screening_model.keras is present before running detection."
        ),
        "error_screening_failed": "Leaf screening validation failed. Please try another clear leaf image. Details: {error}",
        "screening_status_leaf": "Leaf image verified (Screening confidence: {score:.1f}%)",
        "screening_status_non_leaf": "Screening score — Non-leaf: {non_leaf:.1f}% | Leaf: {leaf:.1f}%",
        "screening_status_uncertain": "Screening score — Leaf: {leaf:.1f}% | Non-leaf: {non_leaf:.1f}%",
        "screening_spinner": "Checking whether the uploaded image shows a plant leaf...",
        "image_meta_caption": "Format: {format} · Resolution: {width}×{height} px · Size: {size_kb:.1f} KB",
        "summary_card_score": "Model Score",
        "top3_heading": "Top-3 Predictions",
        "top3_rank": "Rank",
        "top3_crop": "Crop",
        "top3_disease": "Disease / Condition",
        "top3_score": "Model Score",
        "top3_chart_title": "Top-3 Model Scores (%)",
        "top3_disclaimer": (
            "These scores are raw neural network outputs based on the PlantVillage dataset—"
            "they are not calibrated probabilities and do not guarantee diagnostic accuracy."
        ),
        "confidence_level_high": "High Score (Confirmation Required)",
        "confidence_level_medium": "Moderate Score (Uncertain)",
        "confidence_level_low": "Low Score (Unreliable)",
        "general_prediction_disclaimer": (
            "This is an AI prediction, not a confirmed agricultural diagnosis. "
            "Confidence is not a guarantee of correctness."
        ),
        "disease_info_heading": "Disease Information",
        "label_crop": "Crop:",
        "label_condition": "Condition:",
        "symptoms_heading": "Common Symptoms",
        "causes_heading": "Possible Causes",
        "prevention_heading": "Prevention Methods",
        "recommendations_heading": "General Farming Recommendations",
        "unknown_class_warning": (
            "This predicted class is not in the verified disease database. "
            "Showing safe general farming guidance instead."
        ),
        "expert_confirm_info": (
            "These are general farming recommendations. Confirm the disease "
            "with a local agricultural expert before choosing any treatment."
        ),
        "dataset_caption": (
            "AI results are based on the PlantVillage dataset. "
            "Real-world field conditions may differ."
        ),
        "prediction_error": (
            "Prediction failed. Please check the image and model files. Details: {error}"
        ),
        # Scan History
        "history_heading": "Previous Scans",
        "history_item_title": "Scan {index}",
        "history_prediction_label": "Prediction:",
        "history_crop_label": "Crop:",
        "history_confidence_label": "Confidence:",
        "history_datetime_label": "Date and time:",
        "history_healthy_status": "Healthy prediction",
        "history_disease_status": "Possible disease prediction",
        "history_empty": "No scans yet. Visit Disease Detection to begin.",
        "history_scan_id_label": "Scan ID:",
        "history_delete_button": "Delete",
        "history_deleted_message": "Scan #{scan_id} deleted.",
        "history_clear_button": "Clear All History",
        "history_clear_confirm_warning": "Are you sure you want to permanently delete all {count} saved scans? This action cannot be undone.",
        "history_clear_confirm_button": "Yes, Delete All",
        "history_clear_cancel_button": "Cancel",
        "history_cleared_message": "Cleared {count} scan(s) from history.",
        "database_error": "Could not update scan history database. Details: {error}",
        # About
        "about_heading": "About AgroVision AI",
        "about_description": (
            "AgroVision AI is an intelligent agriculture platform designed to help "
            "farmers screen crop leaf images for possible diseases using artificial intelligence."
        ),
        "about_features_heading": "Features",
        "about_feature_1": "AI crop disease screening (15 classes across Bell Pepper, Potato, and Tomato)",
        "about_feature_2": "Prediction confidence display with low-confidence warnings",
        "about_feature_3": "Disease symptoms, possible causes, prevention, and farming guidance",
        "about_feature_4": "Persistent SQLite scan history and dashboard summary metrics",
        "about_feature_5": "English and Tamil language support",
        "about_tech_heading": "Technology Stack",
        "about_tech_1": "Python",
        "about_tech_2": "Streamlit",
        "about_tech_3": "TensorFlow & Keras",
        "about_tech_4": "MobileNetV2",
        "about_tech_5": "NumPy & Pillow",
        "about_note_heading": "Important Note",
        "about_note_body": (
            "AgroVision AI provides preliminary image-based screening. "
            "Model predictions are based on the PlantVillage dataset and may differ "
            "from real-world field conditions. It does not replace professional "
            "agricultural diagnosis."
        ),
    },
    "தமிழ்": {
        # General / Header / Sidebar
        "app_subtitle": "உங்கள் நுண்ணறிவு வேளாண்மை உதவியாளர்",
        "sidebar_tagline": "ஸ்மார்ட் வேளாண்மை தளம்",
        "language_label": "Language / மொழி",
        "navigation_label": "வழிசெலுத்தல்",
        "nav_dashboard": "முகப்புப் பலகை",
        "nav_detection": "நோய் கண்டறிதல்",
        "nav_history": "ஸ்கேன் வரலாறு",
        "nav_about": "பற்றி",
        "welcome_title": "{app_name} தளத்திற்கு வரவேற்கிறோம்",
        "footer_text": "{app_name} | பதிப்பு {version} | ஸ்மார்ட் வேளாண்மை தளம்",
        # Dashboard
        "dashboard_heading": "வேளாண்மை முகப்புப் பலகை",
        "metric_total_scans": "மொத்த ஸ்கேன்கள்",
        "metric_healthy_crops": "ஆரோக்கியமான பயிர்கள்",
        "metric_diseased_crops": "நோயுள்ள பயிர்கள்",
        "metric_avg_confidence": "சராசரி நம்பிக்கை",
        "dashboard_filters_heading": "வடிகட்டிகள்",
        "filter_date_range": "தேதி வரம்பு",
        "filter_crop_type": "பயிர் வகை",
        "filter_health_status": "ஆரோக்கிய நிலை",
        "filter_all": "அனைத்தும்",
        "filter_healthy_only": "ஆரோக்கியம்",
        "filter_diseased_only": "நோயுள்ளது",
        "chart_disease_dist_title": "நோய் பரவல்",
        "chart_disease_dist_x": "நோய் / நிலை",
        "chart_disease_dist_y": "ஸ்கேன் எண்ணிக்கை",
        "chart_crop_dist_title": "பயிர் பரவல்",
        "chart_health_status_title": "ஆரோக்கியமானவை vs நோயுள்ளவை",
        "chart_scan_activity_title": "காலப்போக்கில் ஸ்கேன் செயல்பாடு",
        "chart_scan_activity_x": "தேதி",
        "chart_scan_activity_y": "ஸ்கேன்கள்",
        "dashboard_empty_title": "இதுவரை ஸ்கேன்கள் பதிவு செய்யப்படவில்லை",
        "dashboard_empty_body": (
            "உங்கள் முதல் ஸ்கேனுக்குப் பிறகு இந்த பகுப்பாய்வுப் பலகை தானாகவே புதுப்பிக்கப்படும். "
            "இலைப் படத்தைப் பதிவேற்ற இடது பக்கத்தில் உள்ள 'நோய் கண்டறிதல்' பக்கத்திற்குச் செல்லவும்."
        ),
        "dashboard_filter_empty": "தேர்ந்தெடுக்கப்பட்ட வடிகட்டிகளுக்குப் பொருந்தும் ஸ்கேன்கள் இல்லை. வடிகட்டிகளை மாற்றி மீண்டும் முயற்சிக்கவும்.",
        "recent_scan_crop": "பயிர்",
        "recent_scan_disease": "கணிப்பு",
        "recent_scan_confidence": "நம்பிக்கை",
        "recent_scan_time": "தேதி & நேரம்",
        "recent_scan_status": "நிலை",
        "dashboard_welcome_heading": "AgroVision AI தளத்திற்கு வரவேற்கிறோம்",
        "dashboard_welcome_body": (
            "செயற்கை நுண்ணறிவு மூலம் பயிர் இலைப் படங்களைப் பரிசோதித்து, "
            "சாத்தியமான நோய்களைக் கண்டறிந்து பொதுவான வேளாண் வழிகாட்டுதல்களைப் பெறுங்கள்."
        ),
        "dashboard_cta_info": "இலையை ஆய்வு செய்ய இடது பக்கப் பட்டியலில் 'நோய் கண்டறிதல்' என்பதைத் தேர்ந்தெடுக்கவும்.",
        "recent_scans_heading": "சமீபத்திய ஸ்கேன்கள்",
        "confidence_suffix": "{confidence:.2f}% நம்பிக்கை",
        "status_healthy_badge": "ஆரோக்கியம்",
        "status_disease_badge": "சாத்தியமான நோய்",
        # Disease Detection
        "detection_heading": "AI பயிர் நோய் கண்டறிதல்",
        "detection_intro": "சாத்தியமான நோயைக் கண்டறிய பயிர் இலையின் படத்தைப் பதிவேற்றவும்.",
        "upload_label": "இலைப் படத்தைத் தேர்ந்தெடுக்கவும்",
        "upload_help": "தெளிவான, நல்ல வெளிச்சமுள்ள JPG, JPEG அல்லது PNG வடிவ ஒற்றை இலைப் படத்தைப் பதிவேற்றவும்.",
        "uploaded_caption": "பதிவேற்றப்பட்ட பயிர் இலை",
        "detect_button": "நோயைக் கண்டறி",
        "analyzing_spinner": "AI உங்கள் பயிர் படத்தை ஆய்வு செய்கிறது...",
        "result_heading": "AI ஆய்வு முடிவு",
        "result_healthy_status": "ஆரோக்கியமான இலை என கணிக்கப்பட்டுள்ளது",
        "result_disease_status": "சாத்தியமான பயிர் நோய் கண்டறியப்பட்டுள்ளது",
        "confidence_label": "கணிப்பு நம்பிக்கை",
        "low_confidence_warning": (
            "குறைந்த நம்பிக்கை மதிப்பு: இந்தக் கணிப்பு நம்பகமானதாக இல்லாமல் போகலாம். "
            "தெளிவான, நல்ல வெளிச்சமுள்ள ஒற்றை இலைப் படத்தைப் பயன்படுத்தி உள்ளூர் வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்."
        ),
        "medium_confidence_warning": (
            "மிதமான நம்பிக்கை மதிப்பு: இந்தக் கணிப்பில் சிறிது நிச்சயமற்ற தன்மை உள்ளது. "
            "கீழே உள்ள முதல் 3 கணிப்புகளைப் பார்த்து உள்ளூர் வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்."
        ),
        "high_confidence_info": (
            "முன்னணி கணிப்பு கீழே காட்டப்பட்டுள்ளது. குறிப்பு: அதிக மாதிரி மதிப்பு நோய் உறுதி "
            "என்பதற்கான ஆதாரம் அல்ல—எந்த நடவடிக்கையும் எடுக்கும் முன் உள்ளூர் வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்."
        ),
        "error_empty_file": "பதிவேற்றப்பட்ட கோப்பு காலியாக உள்ளது. சரியான JPG, JPEG அல்லது PNG இலைப் படத்தைத் தேர்ந்தெடுக்கவும்.",
        "error_invalid_extension": "ஆதரிக்கப்படாத கோப்பு வகை. JPG, JPEG அல்லது PNG படத்தைப் பதிவேற்றவும்.",
        "error_invalid_format": "பதிவேற்றப்பட்ட கோப்பு சரியான JPEG அல்லது PNG படம் அல்ல.",
        "error_file_too_large": "கோப்பு மிகப் பெரியதாக உள்ளது ({size_mb:.1f} MB). அதிகபட்ச அனுமதிக்கப்பட்ட அளவு {max_mb} MB.",
        "error_corrupted_image": "இந்தப் படத்தைப் படிக்க முடியவில்லை அல்லது அது சேதமடைந்துள்ளது. வேறொரு தெளிவான இலைப் படத்தைப் பதிவேற்றவும்.",
        "error_non_leaf_image": "தவறான படம். பயிர் அல்லது தாவர இலையின் தெளிவான படத்தை நோய் கண்டறிதலுக்காக பதிவேற்றவும்.",
        "warning_uncertain_leaf": (
            "நிச்சயமற்ற படம்: இந்தப் படம் ஒரு பயிர் இலையைக் காட்டுகிறதா என்பதை சரிபார்ப்பு மாதிரி உறுதிப்படுத்த முடியவில்லை. "
            "ஒற்றை தாவர இலையின் தெளிவான, அருகிலுள்ள படத்தைப் பதிவேற்றவும்."
        ),
        "info_whole_plant_detected": (
            "தாவரப் படம் கண்டறியப்பட்டது. துல்லியமான நோய் கண்டறிதலுக்கு "
            "பாதிக்கப்பட்ட இலையின் தெளிவான நெருக்கமான படத்தைப் பதிவேற்றவும்."
        ),
        "screening_status_whole_plant": "முழுத் தாவரம் கண்டறியப்பட்டது ({score:.1f}%)",
        "proceed_whole_plant_button": "ஆரம்பகட்டப் பரிசோதனையைத் தொடரவும்",
        "error_screening_unavailable": (
            "இலை சரிபார்ப்பு மாதிரி தற்போது கிடைக்கவில்லை. "
            "நோய் கண்டறிதலை இயக்கும் முன் models/leaf_screening_model.keras கோப்பு உள்ளதா என உறுதிப்படுத்தவும்."
        ),
        "error_screening_failed": "இலை சரிபார்ப்பு தோல்வியடைந்தது. வேறொரு தெளிவான இலைப் படத்தை முயற்சிக்கவும். விவரம்: {error}",
        "screening_status_leaf": "இலைப் படம் உறுதிப்படுத்தப்பட்டது (சரிபார்ப்பு நம்பிக்கை: {score:.1f}%)",
        "screening_status_non_leaf": "சரிபார்ப்பு மதிப்பு — இலை அல்லாதது: {non_leaf:.1f}% | இலை: {leaf:.1f}%",
        "screening_status_uncertain": "சரிபார்ப்பு மதிப்பு — இலை: {leaf:.1f}% | இலை அல்லாதது: {non_leaf:.1f}%",
        "screening_spinner": "பதிவேற்றப்பட்ட படம் தாவர இலையா என்பதைச் சரிபார்க்கிறது...",
        "image_meta_caption": "வடிவம்: {format} · அளவு: {width}×{height} px · கோப்பு அளவு: {size_kb:.1f} KB",
        "summary_card_score": "மாதிரி மதிப்பு",
        "top3_heading": "முதல் 3 கணிப்புகள்",
        "top3_rank": "தரவரிசை",
        "top3_crop": "பயிர்",
        "top3_disease": "நோய் / நிலை",
        "top3_score": "மாதிரி மதிப்பு",
        "top3_chart_title": "முதல் 3 மாதிரி மதிப்புகள் (%)",
        "top3_disclaimer": (
            "இந்த மதிப்புகள் PlantVillage தரவுத்தொகுப்பை அடிப்படையாகக் கொண்ட மாதிரி வெளியீடுகள் மட்டுமே—"
            "அவை அளவீடு செய்யப்பட்ட நிகழ்தகவுகள் அல்ல; நோய் கண்டறிதல் துல்லியத்திற்கு உத்தரவாதம் அளிக்காது."
        ),
        "confidence_level_high": "அதிக மதிப்பு (உறுதிப்படுத்தல் தேவை)",
        "confidence_level_medium": "மிதமான மதிப்பு (நிச்சயமற்றது)",
        "confidence_level_low": "குறைந்த மதிப்பு (நம்பகமற்றது)",
        "general_prediction_disclaimer": (
            "இது ஒரு AI கணிப்பு மட்டுமே; உறுதிப்படுத்தப்பட்ட வேளாண் நோய் கண்டறிதல் அல்ல. "
            "அதிக நம்பிக்கை மதிப்பு கணிப்பு சரி என்பதற்கான உத்தரவாதம் அல்ல."
        ),
        "disease_info_heading": "நோய் விவரங்கள்",
        "label_crop": "பயிர்:",
        "label_condition": "நிலை:",
        "symptoms_heading": "பொதுவான அறிகுறிகள்",
        "causes_heading": "சாத்தியமான காரணங்கள்",
        "prevention_heading": "தடுப்பு முறைகள்",
        "recommendations_heading": "பொதுவான வேளாண் பரிந்துரைகள்",
        "unknown_class_warning": (
            "இந்தக் கணிக்கப்பட்ட வகை சரிபார்க்கப்பட்ட நோய் தரவுத்தளத்தில் இல்லை. "
            "பாதுகாப்பான பொதுவான வேளாண் வழிகாட்டுதல் காட்டப்படுகிறது."
        ),
        "expert_confirm_info": (
            "இவை பொதுவான வேளாண் பரிந்துரைகள் மட்டுமே. எந்தச் சிகிச்சையையும் "
            "தேர்ந்தெடுக்கும் முன் உள்ளூர் வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்."
        ),
        "dataset_caption": (
            "AI முடிவுகள் PlantVillage தரவுத்தொகுப்பை அடிப்படையாகக் கொண்டவை. "
            "உண்மையான வயல் நிலைமைகள் மாறுபடலாம்."
        ),
        "prediction_error": (
            "கணிப்பு தோல்வியடைந்தது. படம் மற்றும் மாதிரி கோப்புகளைச் சரிபார்க்கவும். விவரம்: {error}"
        ),
        # Scan History
        "history_heading": "முந்தைய ஸ்கேன்கள்",
        "history_item_title": "ஸ்கேன் {index}",
        "history_prediction_label": "கணிப்பு:",
        "history_crop_label": "பயிர்:",
        "history_confidence_label": "நம்பிக்கை:",
        "history_datetime_label": "தேதி மற்றும் நேரம்:",
        "history_healthy_status": "ஆரோக்கியமான கணிப்பு",
        "history_disease_status": "சாத்தியமான நோய் கணிப்பு",
        "history_empty": "இதுவரை ஸ்கேன்கள் எதுவும் இல்லை. தொடங்க 'நோய் கண்டறிதல்' பக்கத்திற்குச் செல்லவும்.",
        "history_scan_id_label": "ஸ்கேன் எண்:",
        "history_delete_button": "நீக்கு",
        "history_deleted_message": "ஸ்கேன் #{scan_id} நீக்கப்பட்டது.",
        "history_clear_button": "அனைத்து வரலாற்றையும் அழி",
        "history_clear_confirm_warning": "சேமிக்கப்பட்ட {count} ஸ்கேன்களையும் நிரந்தரமாக நீக்க விரும்புகிறீர்களா? இதை மீண்டும் மீட்டெடுக்க முடியாது.",
        "history_clear_confirm_button": "ஆம், அனைத்தையும் நீக்கு",
        "history_clear_cancel_button": "ரத்து செய்",
        "history_cleared_message": "{count} ஸ்கேன்(கள்) வரலாற்றிலிருந்து நீக்கப்பட்டன.",
        "database_error": "ஸ்கேன் வரலாறு தரவுத்தளத்தைப் புதுப்பிக்க முடியவில்லை. விவரம்: {error}",
        # About
        "about_heading": "AgroVision AI பற்றி",
        "about_description": (
            "AgroVision AI என்பது செயற்கை நுண்ணறிவு மூலம் பயிர் இலைப் படங்களைப் பரிசோதித்து, "
            "சாத்தியமான நோய்களைக் கண்டறிய விவசாயிகளுக்கு உதவும் நுண்ணறிவு வேளாண்மை தளமாகும்."
        ),
        "about_features_heading": "அம்சங்கள்",
        "about_feature_1": "AI பயிர் நோய் பரிசோதனை (குடைமிளகாய், உருளைக்கிழங்கு, தக்காளி - 15 வகைகள்)",
        "about_feature_2": "குறைந்த நம்பிக்கை எச்சரிக்கைகளுடன் கணிப்பு நம்பிக்கை காட்சி",
        "about_feature_3": "நோய் அறிகுறிகள், காரணங்கள், தடுப்பு முறைகள் மற்றும் வேளாண் வழிகாட்டுதல்",
        "about_feature_4": "நிரந்தர SQLite ஸ்கேன் வரலாறு மற்றும் முகப்புப் பலகை சுருக்க விவரங்கள்",
        "about_feature_5": "ஆங்கிலம் மற்றும் தமிழ் மொழி ஆதரவு",
        "about_tech_heading": "தொழில்நுட்பங்கள்",
        "about_tech_1": "Python",
        "about_tech_2": "Streamlit",
        "about_tech_3": "TensorFlow & Keras",
        "about_tech_4": "MobileNetV2",
        "about_tech_5": "NumPy & Pillow",
        "about_note_heading": "முக்கிய குறிப்பு",
        "about_note_body": (
            "AgroVision AI படத்தின் அடிப்படையிலான ஆரம்பகட்ட பரிசோதனையை மட்டுமே வழங்குகிறது. "
            "மாதிரி கணிப்புகள் PlantVillage தரவுத்தொகுப்பை அடிப்படையாகக் கொண்டவை என்பதால் "
            "வயல் நிலைமைகள் மாறுபடலாம். இது தொழில்முறை வேளாண் நோய் கண்டறிதலுக்கு மாற்று அல்ல."
        ),
    },
}


DISEASE_INFO_TA: Dict[str, Dict] = {
    "Pepper__bell___Bacterial_spot": {
        "crop": "குடைமிளகாய்",
        "disease": "பாக்டீரியா புள்ளி நோய்",
        "symptoms": [
            "இலைகளில் சிறிய, நீரில் நனைந்தாற்போன்ற புள்ளிகள் தோன்றி அடர் பழுப்பு அல்லது கருப்பாக மாறும்",
            "புள்ளிகளைச் சுற்றி மஞ்சள் நிற வளையம் காணப்படலாம்",
            "கடுமையாகப் பாதிக்கப்பட்ட இலைகள் மஞ்சளாகி முன்கூட்டியே உதிர்ந்துவிடும்",
            "காய்களில் மேடான, சொரசொரப்பான புள்ளிகள் தோன்றக்கூடும்",
        ],
        "causes": [
            "Xanthomonas வகை பாக்டீரியா தொற்று",
            "வெப்பம், அதிக ஈரப்பதம் மற்றும் மழைக்காலம் பரவலைத் தூண்டும்",
            "மழை அல்லது மேலிருந்து நீர்ப்பாசனம் செய்யும்போது நீர் தெறித்துப் பரவும்",
            "தொற்றுள்ள விதைகள், நாற்றுகள் அல்லது பயிர் எச்சங்கள் மூலம் நுழையலாம்",
        ],
        "prevention": [
            "சான்றளிக்கப்பட்ட நோய் இல்லாத விதைகள் மற்றும் ஆரோக்கியமான நாற்றுகளைப் பயன்படுத்தவும்",
            "மேலிருந்து நீர் தெளிப்பதைத் தவிர்த்து, இலைகள் உலர்ந்திருக்கும்போது வயலில் வேலை செய்யவும்",
            "நல்ல காற்றோட்டத்திற்குப் போதிய பயிர் இடைவெளி பராமரிக்கவும்",
            "அறுவடைக்குப் பிறகு பாதிக்கப்பட்ட பயிர் எச்சங்களை அகற்றிப் பாதுகாப்பாக அப்புறப்படுத்தவும்",
            "மாற்றுப் பயிர் சுழற்சியைப் பின்பற்றவும்",
        ],
        "recommendations": [
            "அருகிலுள்ள குடைமிளகாய் மற்றும் தக்காளிச் செடிகளில் இதே போன்ற புள்ளிகள் உள்ளதா எனப் பரிசோதிக்கவும்",
            "மேலும் பரவாமல் தடுக்க கடுமையாகப் பாதிக்கப்பட்ட செடிகளைத் தனிமைப்படுத்தவும்",
            "அறிகுறி உள்ள செடிகளைக் கையாண்ட பின் கருவிகளையும் கைகளையும் சுத்தம் செய்யவும்",
            "எந்தச் சிகிச்சையையும் தேர்ந்தெடுக்கும் முன் உள்ளூர் வேளாண் விரிவாக்க அதிகாரியிடம் உறுதிப்படுத்தவும்",
        ],
    },
    "Pepper__bell___healthy": {
        "crop": "குடைமிளகாய்",
        "disease": "ஆரோக்கியம்",
        "symptoms": [
            "படத்தில் தெளிவான இலை நோய் அறிகுறிகள் எதுவும் கண்டறியப்படவில்லை",
            "இலைகள் புள்ளிகள் அல்லது கறைகள் இன்றிச் சீரான நிறத்துடன் காணப்படுகின்றன",
        ],
        "causes": [
            "பதிவேற்றப்பட்ட படத்தில் காணப்படும் நிலைமைகளில் செடி ஆரோக்கியமாக உள்ளது",
        ],
        "prevention": [
            "இலைகளை நனைக்காமல் மண் மட்டத்தில் சீரான நீர்ப்பாசனம் செய்யவும்",
            "சமநிலையான மண் ஊட்டச்சத்து மற்றும் நல்ல வடிகால் வசதியை உறுதிப்படுத்தவும்",
            "நல்ல வளர்ச்சிக்குப் போதிய இடைவெளி மற்றும் சூரிய ஒளியை வழங்கவும்",
            "வயலைக் களைகள் மற்றும் உதிர்ந்த இலை எச்சங்களின்றிச் சுத்தமாக வைக்கவும்",
        ],
        "recommendations": [
            "இலையின் அடிப்பகுதி, தண்டு மற்றும் காய்களைத் தொடர்ந்து கண்காணிக்கவும்",
            "ஆரம்பகட்டத் தொற்று அல்லது வேர் பிரச்சினைகள் ஒரு இலைப் படத்தில் தெரியாமல் போகலாம்",
            "பயிர் ஆரோக்கியத்தைக் கண்காணிக்க அவ்வப்போது ஸ்கேன் செய்து பதிவு செய்யவும்",
        ],
    },
    "Potato___Early_blight": {
        "crop": "உருளைக்கிழங்கு",
        "disease": "ஆரம்ப கருகல் நோய் (Early Blight)",
        "symptoms": [
            "பழைய, கீழ் இலைகளில் சிறிய அடர் பழுப்பு வட்டப் புள்ளிகள் தோன்றும்",
            "பெரிய புள்ளிகளில் பொதுவாக வட்ட வளையங்கள் (இலக்கு வடிவம்) காணப்படும்",
            "பாதிக்கப்பட்ட பகுதியைச் சுற்றி இலை திசு மஞ்சளாக மாறும்",
            "பாதிக்கப்பட்ட இலைகள் உலர்ந்து, வாடி, காலப்போக்கில் உதிரலாம்",
        ],
        "causes": [
            "Alternaria solani என்ற பூஞ்சைத் தொற்று",
            "வெப்பம், அதிக ஈரப்பதம் மற்றும் மாறிமாறி ஈரமும் உலர்வும் உள்ள வானிலை சாதகமாகும்",
            "ஊட்டச்சத்துக் குறைபாடு அல்லது மன அழுத்தத்தில் உள்ள செடிகள் எளிதில் பாதிக்கப்படும்",
            "பூஞ்சை வித்துகள் பயிர் எச்சங்கள் மற்றும் மண்ணில் அடுத்த பருவம் வரை உயிர்வாழும்",
        ],
        "prevention": [
            "அறுவடைக்குப் பின் பாதிக்கப்பட்ட பயிர் எச்சங்களை அகற்றி அப்புறப்படுத்தவும்",
            "உருளைக்கிழங்கு மற்றும் தக்காளி தவிர மற்ற பயிர்களுடன் பல பருவ சுழற்சி செய்யவும்",
            "சான்றளிக்கப்பட்ட நோய் இல்லாத விதைக்கிழங்குகளைப் பயன்படுத்தவும்",
            "சமநிலையான உரமிடுதலைப் பராமரித்து நீர் தட்டுப்பாட்டைத் தவிர்க்கவும்",
            "இலைகள் நீண்ட நேரம் ஈரமாக இருப்பதைத் தவிர்க்க செடியின் அடிப்பகுதியில் நீர் பாய்ச்சவும்",
        ],
        "recommendations": [
            "வெப்பமான, ஈரப்பதமான வானிலையில் கீழ் இலைகளைத் தொடர்ந்து ஆய்வு செய்யவும்",
            "காற்றோட்டத்தை மேம்படுத்த கடுமையாகப் பாதிக்கப்பட்ட கீழ் இலைகளை அகற்றலாம்",
            "இலைகள் ஈரமாக இருக்கும்போது வயலில் வேலை செய்வதைத் தவிர்க்கவும்",
            "எந்தவொரு பயிர் பாதுகாப்பு மருந்தையும் பயன்படுத்தும் முன் வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்",
        ],
    },
    "Potato___Late_blight": {
        "crop": "உருளைக்கிழங்கு",
        "disease": "பிற்கால கருகல் நோய் (Late Blight)",
        "symptoms": [
            "இலைகளில் அடர் பச்சை முதல் பழுப்பு நிற ஒழுங்கற்ற, நீரில் நனைந்த திட்டுகள்",
            "இலை நுனி அல்லது ஓரங்களில் தொடங்கி ஈரப்பதமான வானிலையில் வேகமாகப் பரவும்",
            "ஈரமான சூழலில் இலையின் அடிப்பகுதியில் வெள்ளை, பஞ்சு போன்ற வளர்ச்சி காணப்படலாம்",
            "கடுமையான நிலையில் தண்டுகள் மற்றும் கிழங்குகளிலும் அடர் நிற அழுகல் தோன்றலாம்",
        ],
        "causes": [
            "Phytophthora infestans என்ற நீர் பூஞ்சை (oomycete) தொற்று",
            "குளிர், மழை மற்றும் அதிக ஈரப்பதம் கொண்ட வானிலையில் வேகமாகப் பரவும்",
            "காற்றில் பரவும் வித்துகள் மற்றும் மழைத் தெறிப்பு மூலம் விரைவாகப் பரவும்",
            "தொற்றுள்ள விதைக்கிழங்குகள் மற்றும் தானாக முளைத்த உருளைச்செடிகளில் உயிர்வாழலாம்",
        ],
        "prevention": [
            "சான்றளிக்கப்பட்ட நோய் இல்லாத விதைக்கிழங்குகளை நடவும்",
            "அதிகப்படியான மேலிருந்து நீர்ப்பாசனத்தைத் தவிர்த்து நல்ல வடிகால் அமைக்கவும்",
            "இலைகள் விரைவாக உலரவும் காற்றோட்டத்திற்கும் சரியான இடைவெளி விடவும்",
            "குளிர், மழை அல்லது பனிமூட்டக் காலங்களில் பயிர்களை நெருக்கமாகக் கண்காணிக்கவும்",
            "பாதிக்கப்பட்ட பயிர் பகுதிகளை ஆரோக்கியமான பயிர்களிலிருந்து தொலைவில் அப்புறப்படுத்தவும்",
        ],
        "recommendations": [
            "இந்நோய் வேகமாகப் பரவும் என்பதால் அருகிலுள்ள உருளைக்கிழங்கு மற்றும் தக்காளிச் செடிகளை உடனே பரிசோதிக்கவும்",
            "பாதிக்கப்பட்ட வரிசைகளிலிருந்து மண் அல்லது செடிப் பகுதிகளை ஆரோக்கியமான இடங்களுக்கு எடுத்துச் செல்ல வேண்டாம்",
            "உடனடியாக உள்ளூர் வேளாண் விரிவாக்க சேவையைத் தொடர்பு கொண்டு உறுதிப்படுத்தவும்",
        ],
    },
    "Potato___healthy": {
        "crop": "உருளைக்கிழங்கு",
        "disease": "ஆரோக்கியம்",
        "symptoms": [
            "படத்தில் தெளிவான இலை நோய் அறிகுறிகள் எதுவும் கண்டறியப்படவில்லை",
            "இலை மேற்பரப்பில் அடர் கறைகள், புள்ளிகள் அல்லது மஞ்சள் நிற மாற்றம் காணப்படவில்லை",
        ],
        "causes": [
            "பதிவேற்றப்பட்ட படத்தில் காணப்படும் நிலைமைகளில் செடி ஆரோக்கியமாக உள்ளது",
        ],
        "prevention": [
            "அதிக நீர் தேங்காமல் மண் மட்டத்தில் சீரான நீர்ப்பாசனம் செய்யவும்",
            "நல்ல வடிகால் மண்ணை உறுதி செய்து கிழங்கு வளர்ச்சிக்குச் சரியான மண் அணைப்பு செய்யவும்",
            "பயிர் சுழற்சியைப் பின்பற்றி வயலைச் சுத்தமாக வைக்கவும்",
            "குளிர் அல்லது ஈரப்பதமான காலங்களில் இலைகளைத் தொடர்ந்து ஆய்வு செய்யவும்",
        ],
        "recommendations": [
            "கருகல் அல்லது அழுத்தத்தின் ஆரம்ப அறிகுறிகளுக்காக மேல் மற்றும் கீழ் இலைகளைத் தொடர்ந்து பார்க்கவும்",
            "ஒற்றை இலைப் படத்தால் கிழங்கு, வேர் மற்றும் தண்டு நிலையை அறிய முடியாது என்பதைக் கருத்தில் கொள்ளவும்",
            "பருவம் முழுவதும் பயிர் நிலையைக் கண்காணிக்க ஸ்கேன் பதிவுகளைப் பராமரிக்கவும்",
        ],
    },
    "Tomato_Bacterial_spot": {
        "crop": "தக்காளி",
        "disease": "பாக்டீரியா புள்ளி நோய்",
        "symptoms": [
            "இலைகளில் சிறிய, அடர் பழுப்பு முதல் கருப்பு நிற நீரில் நனைந்த புள்ளிகள்",
            "புள்ளிகள் எண்ணெய் பிசுக்குடன் தோன்றி சில சமயம் மஞ்சள் வளையத்துடன் இருக்கும்",
            "தொற்று அதிகரித்தால் இலைகள் மஞ்சளாகி, கருகி உதிரும்",
            "பச்சைக் காய்களில் சிறிய, மேடான சொரசொரப்பான புள்ளிகள் தோன்றலாம்",
        ],
        "causes": [
            "Xanthomonas வகை பாக்டீரியா தொற்று",
            "மழைத் தெறிப்பு, மேலிருந்து நீர்ப்பாசனம், கருவிகள் மற்றும் ஈரச் செடிகளைத் தொடுவதால் பரவும்",
            "வெப்பமான, ஈரப்பதமான மற்றும் மழைக்காலம் நோயை வேகப்படுத்தும்",
            "தொற்றுள்ள விதைகள், நாற்றுகள் அல்லது பழைய பயிர் எச்சங்களில் இருக்கலாம்",
        ],
        "prevention": [
            "சான்றளிக்கப்பட்ட நோய் இல்லாத விதைகள் மற்றும் ஆரோக்கியமான நாற்றுகளைப் பயன்படுத்தவும்",
            "மேலிருந்து நீர் தெளிப்பதற்குப் பதிலாகச் சொட்டு நீர் அல்லது கால்வாய் பாசனம் செய்யவும்",
            "காற்றோட்டத்தை மேம்படுத்தப் போதிய இடைவெளி பராமரிக்கவும்",
            "பாதிக்கப்பட்ட பயிர் எச்சங்களை அகற்றித் தக்காளி/மிளகாய் அல்லாத பயிர் சுழற்சி செய்யவும்",
        ],
        "recommendations": [
            "இலைகள் ஈரமாக இருக்கும்போது கவாத்து, கம்பு கட்டுதல் அல்லது அறுவடை செய்வதைத் தவிர்க்கவும்",
            "வரிசைகளுக்கு இடையே கருவிகளைச் சுத்தம் செய்து கிருமி நீக்கம் செய்யவும்",
            "அருகிலுள்ள தக்காளி மற்றும் குடைமிளகாய் செடிகளைக் கண்காணிக்கவும்",
            "எந்தவொரு சிகிச்சையையும் பரிசீலிக்கும் முன் உள்ளூர் வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்",
        ],
    },
    "Tomato_Early_blight": {
        "crop": "தக்காளி",
        "disease": "ஆரம்ப கருகல் நோய் (Early Blight)",
        "symptoms": [
            "பழைய இலைகளில் வட்ட வளையங்களுடன் கூடிய பழுப்பு முதல் அடர் நிறப் புள்ளிகள்",
            "பாதிக்கப்பட்ட புள்ளிகளைச் சுற்றி மஞ்சள் நிறம் பரவும்",
            "இலைகள் படிப்படியாகப் பழுப்பாகி, உலர்ந்து உதிர்ந்துவிடும்",
            "சில நேரங்களில் தண்டில் அல்லது காயின் காம்புப் பகுதியில் அடர் குழிந்த புள்ளிகள் தோன்றும்",
        ],
        "causes": [
            "Alternaria solani என்ற பூஞ்சைத் தொற்று",
            "வெப்பநிலை உயர்வு, அதிக பனி மற்றும் ஈரப்பதம் இதற்குச் சாதகமானவை",
            "வித்துகள் பயிர் எச்சங்களிலும் மண்ணிலும் இருந்து கீழ் இலைகளில் தெறிக்கும்",
            "பலவீனமான அல்லது ஊட்டச்சத்துக் குறைந்த செடிகள் எளிதில் பாதிக்கப்படும்",
        ],
        "prevention": [
            "பாதிக்கப்பட்ட பயிர் எச்சங்களை அகற்றவும்; அவற்றை உரமாக்குவதைத் தவிர்க்கவும்",
            "இலைகளை நனைப்பதைத் தவிர்த்து மண் தெறிப்பைக் குறைக்க மூடாக்கு (mulch) இடவும்",
            "நல்ல இடைவெளி, முட்டுக் கொடுத்தல் மற்றும் காற்றோட்டத்தைப் பராமரிக்கவும்",
            "சோலனேசியஸ் அல்லாத பயிர்களுடன் பயிர் சுழற்சி செய்யவும்",
        ],
        "recommendations": [
            "அறிகுறிகள் பொதுவாகச் செடியின் அடிப்பகுதியில் தொடங்குவதால் கீழ் இலைகளை முதலில் ஆய்வு செய்யவும்",
            "செடியின் அழுத்தத்தைக் குறைக்கச் சமநிலையான நீர் மற்றும் ஊட்டச்சத்தை வழங்கவும்",
            "எந்தச் சிகிச்சையையும் தேர்ந்தெடுக்கும் முன் உள்ளூர் வேளாண் அதிகாரியிடம் உறுதிப்படுத்தவும்",
        ],
    },
    "Tomato_Late_blight": {
        "crop": "தக்காளி",
        "disease": "பிற்கால கருகல் நோய் (Late Blight)",
        "symptoms": [
            "இலைகளில் பெரிய, அடர் நிற, ஒழுங்கற்ற நீரில் நனைந்த திட்டுகள்",
            "பாதிக்கப்பட்ட இலைகள் விரைவாகப் பழுப்பாகி, சுருங்கி, வாடும்",
            "ஈரப்பதமான சூழலில் இலையின் அடிப்பகுதியில் வெள்ளை நிற வளர்ச்சி காணப்படலாம்",
            "தண்டில் அடர் திட்டுகளும் காய்களில் உறுதியான பழுப்பு நிறப் புள்ளிகளும் தோன்றலாம்",
        ],
        "causes": [
            "Phytophthora infestans என்ற நீர் பூஞ்சை (oomycete) தொற்று",
            "குளிர், ஈரப்பதம், பனிமூட்டம் அல்லது மழைக்காலம் இதற்குச் சாதகமானவை",
            "காற்றில் பரவும் வித்துகள் மற்றும் நீர் தெறிப்பு மூலம் வேகமாகப் பரவும்",
            "அருகிலுள்ள தக்காளி மற்றும் உருளைக்கிழங்குப் பயிர்களுக்கு இடையே பரவக்கூடும்",
        ],
        "prevention": [
            "குளிர், மழை மற்றும் ஈரப்பதமான காலங்களில் செடிகளை அடிக்கடி கண்காணிக்கவும்",
            "கடுமையாகப் பாதிக்கப்பட்ட செடிப் பகுதிகளைப் பாதுகாப்பாக அகற்றவும்",
            "காலை நேரத்தில் மண் மட்டத்தில் நீர் பாய்ச்சி இலை ஈரத்தைக் குறைக்கவும்",
            "செடிகளைச் சுற்றி நல்ல இடைவெளி மற்றும் காற்றோட்டத்தைப் பராமரிக்கவும்",
        ],
        "recommendations": [
            "அருகிலுள்ள தக்காளி மற்றும் உருளைக்கிழங்குச் செடிகளை உடனடியாகப் பரிசோதிக்கவும்",
            "பாதிக்கப்பட்ட இடத்திலிருந்து ஆரோக்கியமான பகுதிகளுக்குக் கருவிகள்/ஆடைகள் மூலம் மண் பரவாமல் தடுக்கவும்",
            "உடனடியாக உள்ளூர் வேளாண் வழிகாட்டுதலைப் பெற்று நோயை உறுதிப்படுத்தவும்",
        ],
    },
    "Tomato_Leaf_Mold": {
        "crop": "தக்காளி",
        "disease": "இலைப் பூஞ்சை நோய் (Leaf Mold)",
        "symptoms": [
            "பழைய இலைகளின் மேல் பகுதியில் வெளிர் பச்சை அல்லது மஞ்சள் புள்ளிகள்",
            "இலையின் அடிப்பகுதியில் ஆலிவ்-பச்சை முதல் சாம்பல்-பழுப்பு வெல்வெட் போன்ற பூஞ்சை வளர்ச்சி",
            "பாதிக்கப்பட்ட இலைகள் சுருண்டு, வாடி முன்கூட்டியே உதிரலாம்",
            "பசுமைக்குடில் அல்லது நெருக்கமான பயிர் போன்ற அதிக ஈரப்பதச் சூழலில் பொதுவாகக் காணப்படும்",
        ],
        "causes": [
            "Passalora fulva (முன்பு Fulvia fulva) என்ற பூஞ்சைத் தொற்று",
            "அதிக ஈரப்பதம் மற்றும் குறைந்த காற்றோட்டம் நோயை அதிகப்படுத்தும்",
            "வெப்பமான, காற்றோட்டமில்லாத சூழலில் வித்துகள் வேகமாகப் பெருகும்",
            "பயிர் எச்சங்கள் மற்றும் பசுமைக்குடில் கட்டமைப்புகளில் தங்கலாம்",
        ],
        "prevention": [
            "குறிப்பாகப் பாதுகாக்கப்பட்ட சாகுபடி/பாலிஹவுஸில் காற்றோட்டத்தை மேம்படுத்தவும்",
            "மாலையில் இலைகளை நனைப்பதைத் தவிர்த்து செடியின் அடிப்பகுதியில் நீர் பாய்ச்சவும்",
            "சரியான இடைவெளி விட்டுக் கீழ் இலைகளில் காற்றோட்டம் இருக்குமாறு பராமரிக்கவும்",
            "பருவம் முடிந்ததும் பாதிக்கப்பட்ட இலைகளை அகற்றி இடத்தைச் சுத்தம் செய்யவும்",
        ],
        "recommendations": [
            "பூஞ்சை முதலில் தோன்றும் கீழ் இலைகளின் அடிப்பகுதியை ஆய்வு செய்யவும்",
            "பொருந்தும் இடங்களில் காற்றோட்டம் மூலம் உட்புற ஈரப்பதத்தைக் குறைக்கவும்",
            "உறுதிப்படுத்தலுக்கும் பகுதி சார்ந்த பரிந்துரைகளுக்கும் உள்ளூர் வேளாண் நிபுணரை அணுகவும்",
        ],
    },
    "Tomato_Septoria_leaf_spot": {
        "crop": "தக்காளி",
        "disease": "செப்டோரியா இலைப் புள்ளி நோய்",
        "symptoms": [
            "அடர் பழுப்பு விளிம்பும் வெளிர் சாம்பல்/பழுப்பு மையமும் கொண்ட பல சிறிய வட்டப் புள்ளிகள்",
            "பழைய புள்ளிகளின் மையத்தில் மிகச் சிறிய கருப்புப் புள்ளிகள் காணப்படலாம்",
            "காய் பிடிக்கத் தொடங்கிய பிறகு பொதுவாகக் கீழ், பழைய இலைகளில் முதலில் தோன்றும்",
            "அதிகம் பாதிக்கப்பட்ட இலைகள் மஞ்சளாகி உலர்ந்து முன்கூட்டியே உதிரும்",
        ],
        "causes": [
            "Septoria lycopersici என்ற பூஞ்சைத் தொற்று",
            "பாதிக்கப்பட்ட தக்காளி எச்சங்கள் மற்றும் தொடர்புடைய களைகளில் உயிர்வாழும்",
            "மழைத் தெறிப்பு, மேலிருந்து நீர்ப்பாசனம் மற்றும் ஈர இலை தொடர்பு மூலம் பரவும்",
            "வெப்பம், மழை மற்றும் அதிக ஈரப்பதம் பரவலைத் தூண்டும்",
        ],
        "prevention": [
            "உதிர்ந்த அல்லது பாதிக்கப்பட்ட இலைகள் மற்றும் அறுவடை எச்சங்களை அகற்றி அப்புறப்படுத்தவும்",
            "மண் தெறிப்பைக் குறைக்கச் செடிகளைச் சுற்றி மூடாக்கு இடவும்",
            "மேலிருந்து நீர் தெளிப்பதற்குப் பதிலாக அடிப்பகுதி/சொட்டு நீர் பாசனம் பயன்படுத்தவும்",
            "பயிர் சுழற்சி செய்து வயல் அருகே உள்ள களைகளைக் கட்டுப்படுத்தவும்",
        ],
        "recommendations": [
            "கீழ் இலைகளைத் தொடர்ந்து ஆய்வு செய்து அதிக புள்ளிகள் உள்ள இலைகளைப் பாதுகாப்பாக அகற்றவும்",
            "இலைகள் ஈரமாக இருக்கும்போது வயலில் வேலை செய்வதைத் தவிர்க்கவும்",
            "எந்தச் சிகிச்சையையும் தேர்ந்தெடுக்கும் முன் உள்ளூர் வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்",
        ],
    },
    "Tomato_Spider_mites_Two_spotted_spider_mite": {
        "crop": "தக்காளி",
        "disease": "இருபுள்ளி சிலந்திப் பேன் (Spider Mite)",
        "symptoms": [
            "இலைகளின் மேல் பரப்பில் மிகச் சிறிய மஞ்சள் அல்லது வெளிர் நிறப் புள்ளிகள்",
            "இலைகள் படிப்படியாக வெண்கல நிறம், மஞ்சள் அல்லது உலர்ந்த நிலைக்கு மாறலாம்",
            "இலைகளின் அடிப்பகுதியிலும் தண்டுகளுக்கிடையிலும் மெல்லிய சிலந்தி வலை போன்ற இழைகள் காணப்படலாம்",
            "பூதக்கண்ணாடி கொண்டு பார்த்தால் மிகச் சிறிய நகரும் பூச்சிகள் தெரியலாம்",
        ],
        "causes": [
            "Tetranychus urticae என்ற இருபுள்ளி சிலந்திப் பேன் தாக்குதல்",
            "வெப்பமான, வறண்ட மற்றும் தூசி நிறைந்த வானிலையில் வேகமாகப் பெருகும்",
            "இலையின் அடிப்பகுதியில் இருந்து சாறை உறிஞ்சிச் சேதம் ஏற்படுத்தும்",
            "இயற்கை நன்மை செய்யும் பூச்சிகள் குறையும்போது இவற்றின் எண்ணிக்கை விரைவாக அதிகரிக்கும்",
        ],
        "prevention": [
            "குறிப்பாக வெப்ப மற்றும் வறட்சிக் காலங்களில் இலைகளின் அடிப்பகுதியைத் தொடர்ந்து கண்காணிக்கவும்",
            "வறட்சி அழுத்தத்தைக் குறைக்கச் செடிகளுக்குப் போதிய நீர் பாய்ச்சவும்",
            "வயலைச் சுற்றி தூசியைக் குறைத்து அதிகம் பாதிக்கப்பட்ட களைகளை அகற்றவும்",
            "தேவையற்ற பூச்சிக்கொல்லித் தெளிப்பைத் தவிர்த்து நன்மை செய்யும் பூச்சிகளைப் பாதுகாக்கவும்",
        ],
        "recommendations": [
            "பூதக்கண்ணாடி கொண்டு இலையின் அடிப்பகுதியில் பேன் அல்லது மெல்லிய வலை உள்ளதா என உறுதிப்படுத்தவும்",
            "அருகிலுள்ள செடிகளையும் ஆய்வு செய்து கடுமையாகப் பாதிக்கப்பட்ட இலைகளைத் தனிமைப்படுத்தவும்",
            "பாதுகாப்பான, உள்ளூரில் பரிந்துரைக்கப்பட்ட பூச்சி மேலாண்மைக்கு வேளாண் அதிகாரியை அணுகவும்",
        ],
    },
    "Tomato__Target_Spot": {
        "crop": "தக்காளி",
        "disease": "இலக்குப் புள்ளி நோய் (Target Spot)",
        "symptoms": [
            "சிறிய அடர் பழுப்புப் புள்ளிகள் பெரிதாகி மெல்லிய வளையங்களுடன் வட்டக் கறைகளாக மாறும்",
            "பழைய கறைகளின் மையம் வெளிர் பழுப்பாகவும் ஓரங்கள் அடர் நிறமாகவும் இருக்கும்",
            "புள்ளிகளைச் சுற்றி மஞ்சள் நிறம் தோன்றி இலை கருகி உதிரக்கூடும்",
            "கடுமையான நிலையில் தண்டு மற்றும் காய்களிலும் குழிந்த பழுப்புப் புள்ளிகள் தோன்றலாம்",
        ],
        "causes": [
            "Corynespora cassiicola என்ற பூஞ்சைத் தொற்று",
            "வெப்பநிலை உயர்வு, அதிக ஈரப்பதம் மற்றும் நீண்ட நேர இலை ஈரம் இதற்குச் சாதகமானவை",
            "காற்று, மழைத் தெறிப்பு மற்றும் ஈர இலைகளுடனான தொடர்பு மூலம் வித்துகள் பரவும்",
            "பாதிக்கப்பட்ட பயிர் எச்சங்கள் மற்றும் பிற புரவலன் செடிகளில் உயிர்வாழும்",
        ],
        "prevention": [
            "நல்ல காற்றோட்டத்திற்குப் போதிய இடைவெளி மற்றும் கவாத்து பராமரிக்கவும்",
            "மேலிருந்து நீர்ப்பாசனம் மற்றும் நீண்ட நேர இலை ஈரத்தைத் தவிர்க்கவும்",
            "அறுவடைக்குப் பின் பாதிக்கப்பட்ட பயிர் எச்சங்களை அகற்றி அப்புறப்படுத்தவும்",
            "இயன்ற இடங்களில் பயிர் சுழற்சியைப் பின்பற்றவும்",
        ],
        "recommendations": [
            "இந்நோய் ஆரம்ப கருகல் நோயைப் போல் தோன்றக்கூடும் என்பதால் இலைகளைக் கவனமாகக் கண்காணிக்கவும்",
            "பழைய இலைகள் மற்றும் வளரும் காய்கள் இரண்டையும் ஆய்வு செய்யவும்",
            "எந்தவொரு சிகிச்சையையும் தொடங்கும் முன் உள்ளூர் வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்",
        ],
    },
    "Tomato__Tomato_YellowLeaf__Curl_Virus": {
        "crop": "தக்காளி",
        "disease": "தக்காளி மஞ்சள் இலை சுருட்டு வைரஸ் (TYLCV)",
        "symptoms": [
            "இளைய இலைகள் மேல்நோக்கிச் சுருண்டு கிண்ணம் போல் மாறும்",
            "இலை ஓரங்களிலும் நரம்புகளுக்கு இடையிலும் மஞ்சள் நிறம் பரவும்",
            "இலைகள் சிறியதாகவும் தடிமனாகவும் சுருக்கமாகவும் மாறலாம்",
            "செடி வளர்ச்சி குன்றிப் பூ மற்றும் காய் பிடிப்பு குறையும்",
        ],
        "causes": [
            "Tomato yellow leaf curl virus என்ற வைரஸ் தொற்று",
            "முக்கியமாக வெள்ளை ஈக்கள் (Bemisia tabaci) மூலம் செடிகளுக்குப் பரவும்",
            "வெள்ளை ஈக்கள் அதிகமாக உள்ள இடங்களில் வேகமாகப் பரவும்",
            "வெப்பம் மற்றும் வறட்சியான வானிலை வெள்ளை ஈக்களின் பெருக்கத்தை ஊக்குவிக்கும்",
        ],
        "prevention": [
            "ஆரோக்கியமான, வைரஸ் இல்லாத நாற்றுகளைப் பயன்படுத்தவும்",
            "இலைகளின் அடிப்பகுதியில் வெள்ளை ஈக்கள் உள்ளதா எனத் தொடர்ந்து கண்காணிக்கவும்",
            "வைரஸ் அல்லது வெள்ளை ஈக்கள் தங்கும் களைகளை வயலைச் சுற்றி அகற்றவும்",
            "வைரஸ் பரவலைக் குறைக்கக் கடுமையான அறிகுறி உள்ள செடிகளை ஆரம்பத்திலேயே அகற்றவும்",
        ],
        "recommendations": [
            "வைரஸ் நோய்களைக் குணப்படுத்த முடியாது என்பதால் ஆரம்ப கண்டறிதலும் பரவல் தடுப்பும் மிக முக்கியம்",
            "அருகிலுள்ள செடிகளில் இலை சுருட்டல், மஞ்சள் நிறம் மற்றும் வெள்ளை ஈக்கள் உள்ளதா எனப் பார்க்கவும்",
            "எதிர்ப்புச் சக்தி கொண்ட ரகங்கள் மற்றும் பாதுகாப்பான வெள்ளை ஈ மேலாண்மைக்கு வேளாண் அதிகாரியை அணுகவும்",
        ],
    },
    "Tomato__Tomato_mosaic_virus": {
        "crop": "தக்காளி",
        "disease": "தக்காளி மொசைக் வைரஸ் (ToMV)",
        "symptoms": [
            "இலைகளில் வெளிர் மற்றும் அடர் பச்சை நிற மொசைக் வடிவ திட்டுகள் காணப்படும்",
            "இலைகள் சற்று சிதைந்து, சுருண்டு அல்லது குறுகலாகத் தோன்றலாம்",
            "சில நேரங்களில் செடி வளர்ச்சி குன்றி காய்கள் சமமற்ற முறையில் பழுக்கும்",
            "வெப்பநிலை, செடியின் வயது மற்றும் ரகத்தைப் பொறுத்து அறிகுறிகள் மாறுபடலாம்",
        ],
        "causes": [
            "Tomato mosaic virus என்ற வைரஸ் தொற்று",
            "கைகள், கருவிகள் மற்றும் ஆடைகள் மூலம் மிக எளிதாகப் பரவும்",
            "தொற்றுள்ள விதைகள், பயிர் எச்சங்கள் மற்றும் மண் வழியாகவும் பரவலாம்",
            "கவாத்து, கட்டுதல் அல்லது நாற்று நடுதல் போது சுகாதாரம் இல்லையென்றால் வேகமாகப் பரவும்",
        ],
        "prevention": [
            "சான்றளிக்கப்பட்ட நோய் இல்லாத விதைகள் மற்றும் எதிர்ப்பு ரகங்களைப் பயன்படுத்தவும்",
            "செடிகளுக்கு இடையே கைகளைக் கழுவி, கவாத்து கருவிகளை நன்கு கிருமி நீக்கம் செய்யவும்",
            "அறிகுறி உள்ள செடிகளைத் தொட்ட பின் ஆரோக்கியமான செடிகளைத் தொடுவதைத் தவிர்க்கவும்",
            "பாதிக்கப்பட்ட செடிகளைப் பாதுகாப்பாக அகற்றி அப்புறப்படுத்தவும்; உரமாக்க வேண்டாம்",
        ],
        "recommendations": [
            "வைரஸ் தொற்றுகளுக்கு மருந்து இல்லாததால் சுகாதாரம் மற்றும் பரவல் தடுப்பில் கவனம் செலுத்தவும்",
            "மற்ற நாற்றுகள் மற்றும் வளர்ந்த செடிகளில் மொசைக் புள்ளிகள் அல்லது சிதைவு உள்ளதா எனப் பார்க்கவும்",
            "சந்தேகப்படும் வைரஸ் அறிகுறிகளை உள்ளூர் வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்",
        ],
    },
    "Tomato_healthy": {
        "crop": "தக்காளி",
        "disease": "ஆரோக்கியம்",
        "symptoms": [
            "படத்தில் தெளிவான இலை நோய் அறிகுறிகள் எதுவும் கண்டறியப்படவில்லை",
            "இலைகள் புள்ளிகள், சுருட்டல் அல்லது நிற மாற்றம் இன்றிப் பச்சையாகக் காணப்படுகின்றன",
        ],
        "causes": [
            "பதிவேற்றப்பட்ட படத்தில் காணப்படும் நிலைமைகளில் செடி ஆரோக்கியமாக உள்ளது",
        ],
        "prevention": [
            "இலைகளை நனைக்காமல் மண் மட்டத்தில் சீரான நீர்ப்பாசனம் செய்யவும்",
            "பயிருக்கு நல்ல இடைவெளி, முட்டு மற்றும் காற்றோட்டத்தை வழங்கவும்",
            "வயலைக் களைகள் மற்றும் உதிர்ந்த இலை எச்சங்களின்றிச் சுத்தமாக வைக்கவும்",
            "வழக்கமான பயிர் சுழற்சி மற்றும் சமநிலையான ஊட்டச்சத்தைப் பின்பற்றவும்",
        ],
        "recommendations": [
            "கீழ் இலைகள், அடிப்பகுதி, தண்டு மற்றும் காய்களைத் தொடர்ந்து கண்காணிக்கவும்",
            "ஆரம்பகட்டப் பிரச்சினைகள், பூச்சிகள் அல்லது வேர் நோய்கள் ஒற்றை இலைப் படத்தில் தெரியாமல் போகலாம்",
            "காலப்போக்கில் செடி ஆரோக்கியத்தைக் கண்காணிக்க ஸ்கேன் பதிவுகளைச் சேமிக்கவும்",
        ],
    },
}


UNKNOWN_DISEASE_INFO_TA: Dict = {
    "crop": "அறியப்படாத பயிர்",
    "disease": "அடையாளம் தெரியாத வகை",
    "symptoms": [
        "இந்தக் கணிப்பு வகை சரிபார்க்கப்பட்ட AgroVision AI நோய் தரவுத்தளத்தில் இல்லை.",
        "இலை மற்றும் முழு செடியிலும் புள்ளிகள், நிற மாற்றம், வாடல், வலை அல்லது சுருட்டல் உள்ளதா எனக் கவனமாகப் பார்க்கவும்.",
    ],
    "causes": [
        "பதிவேற்றப்பட்ட படம் ஆதரிக்கப்படும் 15 வகைகளுக்கு வெளியே இருக்கலாம் அல்லது வகுப்பு பெயர் தரவுத்தளத்துடன் பொருந்தாமல் இருக்கலாம்.",
    ],
    "prevention": [
        "நோய் அறிகுறிகள் பரவுகிறதா எனப் பயிரைத் தொடர்ந்து கண்காணிக்கவும்.",
        "மேலிருந்து நீர்ப்பாசனத்தைத் தவிர்த்துச் செடிகளைச் சுற்றி நல்ல காற்றோட்டத்தைப் பராமரிக்கவும்.",
        "கருவிகளைச் சுத்தமாக வைத்து வயல் சுகாதாரத்தைப் பேணவும்.",
    ],
    "recommendations": [
        "அடையாளம் தெரியாத கணிப்பை மட்டுமே நம்பி எந்தச் சிகிச்சையையும் பயன்படுத்த வேண்டாம்.",
        "ஒற்றை இலையின் தெளிவான, நல்ல வெளிச்சமுள்ள படத்தை மீண்டும் எடுத்து உள்ளூர் வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்.",
    ],
}


def get_text(key: str, language: str = DEFAULT_LANGUAGE, **kwargs) -> str:
    """Return a localized UI string with optional formatting arguments."""
    lang = language if language in UI_TRANSLATIONS else DEFAULT_LANGUAGE
    template = UI_TRANSLATIONS[lang].get(
        key,
        UI_TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key),
    )
    if kwargs:
        return template.format(**kwargs)
    return template


def get_supported_languages() -> List[str]:
    """Return list of supported display languages."""
    return list(SUPPORTED_LANGUAGES)


def localize_disease_info(class_name: str, base_info: Dict, language: str = DEFAULT_LANGUAGE) -> Dict:
    """Return disease information localized for the selected language.

    Preserves internal fields (``healthy``, ``is_known``) while translating
    display fields (``crop``, ``disease``, ``symptoms``, ``causes``,
    ``prevention``, ``recommendations``) for Tamil.
    """
    if language != "தமிழ்":
        return dict(base_info)

    ta_entry = DISEASE_INFO_TA.get(class_name) if base_info.get("is_known", True) else UNKNOWN_DISEASE_INFO_TA
    if ta_entry is None:
        ta_entry = UNKNOWN_DISEASE_INFO_TA

    return {
        "crop": ta_entry["crop"],
        "disease": ta_entry["disease"],
        "healthy": base_info.get("healthy", False),
        "symptoms": list(ta_entry["symptoms"]),
        "causes": list(ta_entry["causes"]),
        "prevention": list(ta_entry["prevention"]),
        "recommendations": list(ta_entry["recommendations"]),
        "is_known": base_info.get("is_known", False),
    }


def get_display_label(class_name: str, base_info: Dict, language: str = DEFAULT_LANGUAGE) -> str:
    """Return a clean, localized 'Crop — Disease' label for a model class."""
    localized = localize_disease_info(class_name, base_info, language)
    return f"{localized['crop']} — {localized['disease']}"
