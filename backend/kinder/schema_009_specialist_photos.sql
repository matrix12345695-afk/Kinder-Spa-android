-- Kinder Spa schema, version 9: one photo per specialist, shown on the public site.
SET LOCAL search_path TO kinder;

CREATE TABLE specialist_photos (
    specialist_id  bigint PRIMARY KEY REFERENCES specialists(id),
    content_type   text NOT NULL,
    data           bytea NOT NULL,
    updated_at     timestamptz NOT NULL DEFAULT now()
);
