const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";


export async function analyzeImage({ patient, patientId, file }) {
  const resolvedPatient = patient || { patientId };
  const formData = new FormData();
  formData.append("patient_id", String(resolvedPatient.patientId));
  formData.append("patient_no", resolvedPatient.patientNo || "");
  formData.append("patient_name", resolvedPatient.name || "");
  formData.append("gender", resolvedPatient.gender || "");
  if (resolvedPatient.age !== undefined && resolvedPatient.age !== null) {
    formData.append("age", String(resolvedPatient.age));
  }
  if (resolvedPatient.clinicalInfo) {
    formData.append("clinical_info", resolvedPatient.clinicalInfo);
  }
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/api/images/analyze`, {
    method: "POST",
    body: formData,
  });

  const payload = await response.json();
  if (!response.ok || !payload.success) {
    throw new Error(payload.detail || payload.message || "影像分析失败，请稍后重试");
  }

  return payload.data;
}


export async function fetchRecords({ patientName = "" } = {}) {
  const params = new URLSearchParams();
  if (patientName) {
    params.set("patient_name", patientName);
  }

  const query = params.toString();
  const response = await fetch(`${API_BASE_URL}/api/records${query ? `?${query}` : ""}`);
  const payload = await response.json();
  if (!response.ok || !payload.success) {
    throw new Error(payload.detail || payload.message || "历史记录查询失败，请稍后重试");
  }

  return payload.data;
}


export function buildBackendAssetUrl(path) {
  if (!path) {
    return "";
  }

  if (path.startsWith("http://") || path.startsWith("https://")) {
    return path;
  }

  return `${API_BASE_URL}${path}`;
}
