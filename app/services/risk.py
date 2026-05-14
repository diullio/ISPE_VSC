FAILURE_MODE_OPTIONS = [
    ("overfitting", "Overfitting"),
    ("data_drift", "Data Drift / Desvio de Dados"),
    ("bias", "Bias / Vies Algoritmico"),
    ("hallucination", "Hallucination / Alucinacao"),
    ("irrelevant_features", "Decisao baseada em variaveis irrelevantes"),
    ("performance_drop", "Degradacao de performance"),
    ("human_detection_failure", "Falha de deteccao humana"),
    ("test_data_contamination", "Contaminacao dos dados de teste"),
]


def calculate_rpn(severity: int, probability: int, detectability: int) -> int:
    return severity * probability * detectability


def classify_risk(rpn: int) -> str:
    if rpn >= 150:
        return "high"
    if rpn >= 80:
        return "medium"
    return "low"