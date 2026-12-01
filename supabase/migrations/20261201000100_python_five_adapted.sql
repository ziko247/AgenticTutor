BEGIN;
SET LOCAL ROLE app_owner;
ALTER TABLE app_private.diagnostic_attempts ADD COLUMN IF NOT EXISTS adaptive_python boolean NOT NULL DEFAULT false;
GRANT INSERT (adaptive_python), UPDATE (questionnaire_id) ON app_private.diagnostic_attempts TO app_runtime;

-- Also called after seed.sql on new installations, when Python v1 is available.
CREATE OR REPLACE FUNCTION app_private.publish_python_advanced() RETURNS void
LANGUAGE plpgsql SET search_path = app_private, pg_catalog, pg_temp AS $$
DECLARE
    source uuid;
    bank uuid;
    item record;
    question uuid;
BEGIN
    SELECT id INTO source FROM questionnaires WHERE language_code='python' AND version=1;
    IF source IS NULL OR EXISTS (SELECT FROM questionnaires WHERE language_code='python' AND version=3)
    THEN RETURN; END IF;
    INSERT INTO questionnaires(language_code,version,content_hash)
    SELECT 'python',3,repeat('0',64) RETURNING id INTO bank;
    FOR item IN
        SELECT q.source_key, q.ordinal, q.kind, q.prompt, q.code, q.topic,
               array_agg(o.label ORDER BY o.ordinal) AS options,
               max(o.ordinal) FILTER (WHERE k.correct_option_id=o.id) AS correct
        FROM questions q JOIN answer_options o ON o.question_id=q.id
        LEFT JOIN answer_keys k ON k.question_id=q.id
        WHERE q.questionnaire_id=source AND q.ordinal<=11 GROUP BY q.id
        UNION ALL
        SELECT key, pos, 'technical', 'Que va afficher ce code ?', snippet, NULL, choices, answer
        FROM (VALUES
            ('python-alias',12,E'a = [2]\nb = a\nb.append(5)\nprint(a)',ARRAY['[2]','[2, 5]','[5]','Je ne sais pas encore'],1),
            ('python-slice',13,'print([4, 7, 2, 8, 3][1::2])',ARRAY['[7, 8]','[4, 2, 3]','[7, 2]','Je ne sais pas encore'],0),
            ('python-filter',14,'print([n * 2 for n in range(4) if n % 2])',ARRAY['[0, 4]','[1, 3]','[2, 6]','Je ne sais pas encore'],2),
            ('python-scope',15,E'def suivant(n):\n    return n + 1\nn = 4\nsuivant(n)\nprint(n)',ARRAY['5','4','None','Je ne sais pas encore'],1),
            ('python-dict',16,E'd = {"a": 2}\nprint(d.get("b", 3) + d["a"])',ARRAY['5','3','KeyError','Je ne sais pas encore'],0)
        ) AS advanced(key,pos,snippet,choices,answer)
    LOOP
        INSERT INTO questions(questionnaire_id,source_key,ordinal,kind,prompt,code,topic)
        VALUES(bank,item.source_key,item.ordinal,item.kind,item.prompt,item.code,item.topic) RETURNING id INTO question;
        INSERT INTO answer_options(question_id,ordinal,label)
        SELECT question,i-1,label FROM unnest(item.options) WITH ORDINALITY opts(label,i);
        INSERT INTO answer_keys(question_id,correct_option_id)
        SELECT question,id FROM answer_options WHERE question_id=question AND ordinal=item.correct;
    END LOOP;
    UPDATE questionnaires SET content_hash=(
        SELECT encode(sha256(convert_to(jsonb_agg(jsonb_build_array(q.source_key,q.prompt,q.code,o.ordinal,o.label,
            o.id IS NOT DISTINCT FROM k.correct_option_id) ORDER BY q.ordinal,o.ordinal)::text,'UTF8')),'hex')
        FROM questions q JOIN answer_options o ON o.question_id=q.id LEFT JOIN answer_keys k ON k.question_id=q.id
        WHERE q.questionnaire_id=bank
    ), status='published',published_at=now() WHERE id=bank;
END $$;
SELECT app_private.publish_python_advanced();
UPDATE app_private.schema_version SET version=6 WHERE singleton;
COMMIT;
