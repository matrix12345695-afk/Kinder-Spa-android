-- Kinder Spa schema, version 8: requests from new parents (bot) and one-time bot invites.
SET LOCAL search_path TO kinder;

-- A new parent leaves a request in the bot; reception calls back and turns it into a client.
CREATE TABLE leads (
    id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    chat_id      bigint,
    parent_name  text NOT NULL DEFAULT '',
    phone        text NOT NULL DEFAULT '',
    child        text NOT NULL DEFAULT '',
    service      text NOT NULL DEFAULT '',
    lang         text NOT NULL DEFAULT 'ru',
    status       text NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'done', 'rejected')),
    client_id    bigint REFERENCES clients(id),
    note         text NOT NULL DEFAULT '',
    created_at   timestamptz NOT NULL DEFAULT now(),
    handled_by   bigint REFERENCES users(id),
    handled_at   timestamptz
);
CREATE INDEX leads_new ON leads(created_at) WHERE status = 'new';

-- Reception shows a QR / link; opening it in Telegram links the chat to the client, no password needed.
CREATE TABLE client_invites (
    token_hash  text PRIMARY KEY,
    client_id   bigint NOT NULL REFERENCES clients(id),
    created_by  bigint REFERENCES users(id),
    created_at  timestamptz NOT NULL DEFAULT now(),
    expires_at  timestamptz NOT NULL,
    used_at     timestamptz,
    chat_id     bigint
);
CREATE INDEX client_invites_client ON client_invites(client_id);
