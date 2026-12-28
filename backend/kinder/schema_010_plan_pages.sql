-- Kinder Spa schema, version 10: description and photo of a plan, shown on its page on the site.
SET LOCAL search_path TO kinder;

ALTER TABLE plans ADD COLUMN description_ru text NOT NULL DEFAULT '';
ALTER TABLE plans ADD COLUMN description_uz text NOT NULL DEFAULT '';

CREATE TABLE plan_photos (
    plan_id       bigint PRIMARY KEY REFERENCES plans(id),
    content_type  text NOT NULL,
    data          bytea NOT NULL,
    updated_at    timestamptz NOT NULL DEFAULT now()
);
