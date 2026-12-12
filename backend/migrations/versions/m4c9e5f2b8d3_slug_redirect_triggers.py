"""redirect from the old address when the slug of a published item changes (database triggers)

Replaces the first idea (Directus flows that ran BEFORE the save): those ran before the permission check and before the
database accepted the change, so a refused or failed rename still left a redirect behind, and a redirect on a page that is
still live hides that page. A trigger runs inside the same transaction as the rename: if the change fails, the redirect rolls
back with it. It also covers renames that do not come through Directus (scripts, SQL).

What happens when a published subject / specialization / country / university gets a new slug:
  * old address -> new address is saved in `redirects` (also for everything below it), source = 'auto'
  * a rule that STARTS at the old or at the new address is removed (replaced / would loop when renaming back)
  * a rule that pointed to the old address is re-pointed to the new one (no chains)

Revision ID: m4c9e5f2b8d3
Revises: l3b8d4e1a7c2
"""
from typing import Sequence, Union

from alembic import op

revision: str = "m4c9e5f2b8d3"
down_revision: Union[str, Sequence[str], None] = "l3b8d4e1a7c2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLES = ("subjects", "specializations", "countries", "universities")

FUNCTION = """
CREATE OR REPLACE FUNCTION record_slug_redirect() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  old_paths text[];
  new_paths text[];
  parent_slug text;
  i integer;
BEGIN
  -- only a page that was public has an address worth keeping
  IF OLD.slug IS NULL OR NEW.slug IS NULL OR OLD.slug = NEW.slug OR OLD.status <> 'published' THEN
    RETURN NEW;
  END IF;

  IF TG_TABLE_NAME = 'subjects' THEN
    old_paths := ARRAY['/subjects/' || OLD.slug];
    new_paths := ARRAY['/subjects/' || NEW.slug];
  ELSIF TG_TABLE_NAME = 'countries' THEN
    old_paths := ARRAY['/study-abroad/' || OLD.slug];
    new_paths := ARRAY['/study-abroad/' || NEW.slug];
  ELSIF TG_TABLE_NAME = 'universities' THEN
    old_paths := ARRAY['/universities/' || OLD.slug];
    new_paths := ARRAY['/universities/' || NEW.slug];
  ELSIF TG_TABLE_NAME = 'specializations' THEN
    old_paths := ARRAY['/specializations/' || OLD.slug];
    new_paths := ARRAY['/specializations/' || NEW.slug];
    SELECT slug INTO parent_slug FROM subjects WHERE id = NEW.subject_id;
    IF parent_slug IS NOT NULL THEN
      old_paths := old_paths || ('/subjects/' || parent_slug || '/' || OLD.slug);
      new_paths := new_paths || ('/subjects/' || parent_slug || '/' || NEW.slug);
    END IF;
  ELSE
    RETURN NEW;
  END IF;

  -- from_path is unique, and a rule that starts at an address that is live again would hide that page
  DELETE FROM redirects WHERE from_path = ANY(old_paths) OR from_path = ANY(new_paths);

  FOR i IN 1 .. array_length(old_paths, 1) LOOP
    -- earlier renames of the same page: point them straight at the newest address
    UPDATE redirects SET to_path = new_paths[i] WHERE to_path = old_paths[i];
    INSERT INTO redirects (id, from_path, to_path, permanent, match_children, is_active, source, note)
    VALUES (gen_random_uuid(), old_paths[i], new_paths[i], true, true, true, 'auto',
            'Slug changed from ' || OLD.slug || ' to ' || NEW.slug);
  END LOOP;

  RETURN NEW;
END
$$
"""


def upgrade() -> None:
    op.execute(FUNCTION)
    for t in TABLES:
        op.execute(
            f"CREATE TRIGGER trg_{t}_slug_redirect AFTER UPDATE OF slug ON {t} "
            f"FOR EACH ROW WHEN (OLD.slug IS DISTINCT FROM NEW.slug) EXECUTE FUNCTION record_slug_redirect()"
        )


def downgrade() -> None:
    for t in TABLES:
        op.execute(f"DROP TRIGGER IF EXISTS trg_{t}_slug_redirect ON {t}")
    op.execute("DROP FUNCTION IF EXISTS record_slug_redirect()")
