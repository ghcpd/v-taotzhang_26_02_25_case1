from sqlmesh.core.dialect import normalize_model_name
print(normalize_model_name('"project-id"."dataset"."table"', default_catalog=None, dialect='bigquery'))
print(normalize_model_name('"project-id"."dataset"."table"', default_catalog=None, dialect='spark'))
print(normalize_model_name('"project-id"."dataset"."table"', default_catalog=None, dialect='mysql'))
