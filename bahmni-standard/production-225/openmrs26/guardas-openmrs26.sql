DELIMITER $$
CREATE PROCEDURE IF NOT EXISTS eis_assert_chart_writable(IN chart_id INT)
BEGIN
    DECLARE active_operation CHAR(36) DEFAULT NULL;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET active_operation=NULL;
    SELECT j.operation_id INTO active_operation
    FROM eis_clinical_consolidation j
    WHERE j.secondary_patient_id=chart_id AND j.state='consolidated'
    LIMIT 1 FOR UPDATE;
    IF active_operation IS NOT NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PATIENT_CONSOLIDATED_USE_CURRENT_CHART';
    END IF;
END$$
DELIMITER ;

-- Guards in the separate HCSBA EIS lab, installed by its local DB administrator.
DELIMITER $$
CREATE TRIGGER IF NOT EXISTS `eis_guard_allergy_insert` BEFORE INSERT ON `allergy` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_allergy_update` BEFORE UPDATE ON `allergy` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_bed_patient_assignment_map_insert` BEFORE INSERT ON `bed_patient_assignment_map` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_bed_patient_assignment_map_update` BEFORE UPDATE ON `bed_patient_assignment_map` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_care_team_insert` BEFORE INSERT ON `care_team` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_care_team_update` BEFORE UPDATE ON `care_team` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_cohort_member_insert` BEFORE INSERT ON `cohort_member` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_cohort_member_update` BEFORE UPDATE ON `cohort_member` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_conditions_insert` BEFORE INSERT ON `conditions` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_conditions_update` BEFORE UPDATE ON `conditions` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_encounter_insert` BEFORE INSERT ON `encounter` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_encounter_update` BEFORE UPDATE ON `encounter` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_encounter_diagnosis_insert` BEFORE INSERT ON `encounter_diagnosis` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_encounter_diagnosis_update` BEFORE UPDATE ON `encounter_diagnosis` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_fhir_diagnostic_report_insert` BEFORE INSERT ON `fhir_diagnostic_report` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`subject_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_fhir_diagnostic_report_update` BEFORE UPDATE ON `fhir_diagnostic_report` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`subject_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_medication_administration_insert` BEFORE INSERT ON `medication_administration` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_medication_administration_update` BEFORE UPDATE ON `medication_administration` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_medication_dispense_insert` BEFORE INSERT ON `medication_dispense` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_medication_dispense_update` BEFORE UPDATE ON `medication_dispense` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_note_insert` BEFORE INSERT ON `note` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_note_update` BEFORE UPDATE ON `note` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_obs_insert` BEFORE INSERT ON `obs` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`person_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_obs_update` BEFORE UPDATE ON `obs` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`person_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_order_group_insert` BEFORE INSERT ON `order_group` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_order_group_update` BEFORE UPDATE ON `order_group` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_orders_insert` BEFORE INSERT ON `orders` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_orders_update` BEFORE UPDATE ON `orders` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_patient_insert` BEFORE INSERT ON `patient` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_patient_update` BEFORE UPDATE ON `patient` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_patient_appointment_insert` BEFORE INSERT ON `patient_appointment` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_patient_appointment_update` BEFORE UPDATE ON `patient_appointment` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_patient_identifier_insert` BEFORE INSERT ON `patient_identifier` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_patient_identifier_update` BEFORE UPDATE ON `patient_identifier` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_patient_program_insert` BEFORE INSERT ON `patient_program` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_patient_program_update` BEFORE UPDATE ON `patient_program` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_person_insert` BEFORE INSERT ON `person` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`person_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_person_update` BEFORE UPDATE ON `person` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`person_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_person_address_insert` BEFORE INSERT ON `person_address` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`person_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_person_address_update` BEFORE UPDATE ON `person_address` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`person_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_person_attribute_insert` BEFORE INSERT ON `person_attribute` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`person_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_person_attribute_update` BEFORE UPDATE ON `person_attribute` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`person_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_person_name_insert` BEFORE INSERT ON `person_name` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`person_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_person_name_update` BEFORE UPDATE ON `person_name` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`person_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_relationship_insert` BEFORE INSERT ON `relationship` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`person_a`); CALL eis_assert_chart_writable(NEW.`person_b`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_relationship_update` BEFORE UPDATE ON `relationship` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`person_a`); CALL eis_assert_chart_writable(NEW.`person_b`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_surgical_appointment_insert` BEFORE INSERT ON `surgical_appointment` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_surgical_appointment_update` BEFORE UPDATE ON `surgical_appointment` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_visit_insert` BEFORE INSERT ON `visit` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
CREATE TRIGGER IF NOT EXISTS `eis_guard_visit_update` BEFORE UPDATE ON `visit` FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.`patient_id`); END$$
DELIMITER ;

DELIMITER $$
CREATE TRIGGER IF NOT EXISTS eis_guard_document_reference_insert BEFORE INSERT ON document_reference FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.subject_id); END$$
CREATE TRIGGER IF NOT EXISTS eis_guard_document_reference_update BEFORE UPDATE ON document_reference FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.subject_id); END$$
CREATE TRIGGER IF NOT EXISTS eis_guard_episode_insert BEFORE INSERT ON episode FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.patient_id); END$$
CREATE TRIGGER IF NOT EXISTS eis_guard_episode_update BEFORE UPDATE ON episode FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.patient_id); END$$
CREATE TRIGGER IF NOT EXISTS eis_guard_imaging_study_insert BEFORE INSERT ON imaging_study FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.subject_id); END$$
CREATE TRIGGER IF NOT EXISTS eis_guard_imaging_study_update BEFORE UPDATE ON imaging_study FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.subject_id); END$$
CREATE TRIGGER IF NOT EXISTS eis_guard_immunization_insert BEFORE INSERT ON immunization FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.patient_id); END$$
CREATE TRIGGER IF NOT EXISTS eis_guard_immunization_update BEFORE UPDATE ON immunization FOR EACH ROW BEGIN CALL eis_assert_chart_writable(NEW.patient_id); END$$
DELIMITER ;

