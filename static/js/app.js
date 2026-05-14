document.addEventListener("DOMContentLoaded", () => {
  const algorithmField = document.getElementById("algorithm_type");
  const outputField = document.getElementById("output_nature");
  const criticalityField = document.getElementById("bpx_criticality");
  const autonomyField = document.getElementById("autonomy_level");
  const warningNode = document.getElementById("compliance-warning");

  if (!algorithmField || !outputField || !criticalityField || !autonomyField || !warningNode) {
    return;
  }

  const updateComplianceHints = () => {
    const messages = [];

    if (algorithmField.value === "llm" && autonomyField.value !== "human_in_the_loop") {
      messages.push("LLM precisa de human-in-the-loop antes de seguir.");
    }

    if (
      criticalityField.value === "high" &&
      outputField.value === "probabilistic" &&
      autonomyField.value !== "human_in_the_loop"
    ) {
      messages.push("BPx alto com saida probabilistica exige revisao humana.");
    }

    warningNode.classList.toggle("d-none", messages.length === 0);
    warningNode.textContent = messages.join(" ");
  };

  [algorithmField, outputField, criticalityField, autonomyField].forEach((field) => {
    field.addEventListener("change", updateComplianceHints);
  });

  updateComplianceHints();
});

document.addEventListener("DOMContentLoaded", () => {
  const scoreFields = Array.from(document.querySelectorAll(".fmea-score"));
  const rpnNode = document.getElementById("fmea-rpn-preview");
  const riskClassNode = document.getElementById("fmea-risk-class");

  if (!scoreFields.length || !rpnNode || !riskClassNode) {
    return;
  }

  const classifyRisk = (rpn) => {
    if (rpn >= 150) {
      return "high";
    }
    if (rpn >= 80) {
      return "medium";
    }
    return "low";
  };

  const updatePreview = () => {
    const values = scoreFields.map((field) => Number.parseInt(field.value || "1", 10) || 1);
    const rpn = values.reduce((total, value) => total * value, 1);
    rpnNode.textContent = String(rpn);
    riskClassNode.textContent = classifyRisk(rpn);
  };

  scoreFields.forEach((field) => {
    field.addEventListener("input", updatePreview);
  });

  updatePreview();
});