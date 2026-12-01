SELECT COUNT(*) AS liquibase_changes FROM liquibasechangelog;
SELECT LOCKED AS liquibase_locked FROM liquibasechangeloglock;
SELECT COUNT(*) AS eis_guards
FROM information_schema.TRIGGERS
WHERE TRIGGER_SCHEMA = DATABASE() AND TRIGGER_NAME LIKE 'eis!_guard!_%' ESCAPE '!';
SELECT COUNT(*) AS eis_guard_routine
FROM information_schema.ROUTINES
WHERE ROUTINE_SCHEMA = DATABASE() AND ROUTINE_NAME = 'eis_assert_chart_writable';
SELECT state, COUNT(*) AS operations FROM eis_clinical_consolidation GROUP BY state;
SELECT COUNT(*) AS satellite_metadata FROM eis_identity.patient_identifier_metadata;
SELECT @@log_bin_trust_function_creators AS binarylog_trust;
