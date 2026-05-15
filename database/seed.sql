USE medical_image_ai;

INSERT INTO user (username, password, name, role)
VALUES ('doctor', '123456', '测试医生', 'doctor')
ON DUPLICATE KEY UPDATE
  password = VALUES(password),
  name = VALUES(name),
  role = VALUES(role);

INSERT INTO patient (id, patient_no, name, gender, age, phone)
VALUES (1, 'P20260515001', '演示患者', '女', 42, '')
ON DUPLICATE KEY UPDATE
  patient_no = VALUES(patient_no),
  name = VALUES(name),
  gender = VALUES(gender),
  age = VALUES(age),
  phone = VALUES(phone);

