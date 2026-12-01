START TRANSACTION;

CREATE TEMPORARY TABLE eis_episode_attribution AS
SELECT episode_id, COUNT(DISTINCT patient_id) AS owners, MIN(patient_id) AS candidate
FROM (
    SELECT l.episode_id, e.patient_id FROM episode_encounter l JOIN encounter e USING (encounter_id)
    UNION ALL
    SELECT l.episode_id, p.patient_id FROM episode_patient_program l JOIN patient_program p USING (patient_program_id)
    UNION ALL
    SELECT l.episode_id, v.patient_id FROM episode_visit l JOIN visit v USING (visit_id)
) owners
GROUP BY episode_id;

UPDATE episode ep
JOIN eis_episode_attribution a USING (episode_id)
SET ep.patient_id = a.candidate
WHERE ep.patient_id IS NULL AND a.owners = 1;

SELECT ROW_COUNT() AS episodes_atribuidos;
SELECT COALESCE(SUM(CASE WHEN a.owners > 1 OR (a.owners = 1 AND ep.patient_id <> a.candidate) THEN 1 ELSE 0 END), 0) AS conflictos,
       COALESCE(SUM(CASE WHEN ep.patient_id IS NULL AND COALESCE(a.owners, 0) = 0 THEN 1 ELSE 0 END), 0) AS huerfanos
FROM episode ep LEFT JOIN eis_episode_attribution a USING (episode_id);

COMMIT;
