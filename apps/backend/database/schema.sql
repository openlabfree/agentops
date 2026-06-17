-- Sweet Flower Shop (Our Blooms®) — PostgreSQL schema
-- Source of truth: specs/domain/domain-model.md
-- Database source of truth per .cursor/rules/backend.mdc
--
-- Scope: marketing site — catalog, content, navigation.
-- Out of scope: users, orders, cart, payments, inventory, promo redemption.

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- ---------------------------------------------------------------------------
-- Enumerations
-- ---------------------------------------------------------------------------

CREATE TYPE contact_channel_type AS ENUM (
  'email',
  'external_url'
);

CREATE TYPE contact_channel_placement AS ENUM (
  'nav',
  'footer'
);

CREATE TYPE navigation_target_type AS ENUM (
  'internal_route',
  'mailto',
  'external_url'
);

CREATE TYPE media_role AS ENUM (
  'logo',
  'hero',
  'carousel_item',
  'feature',
  'portrait',
  'grid_item',
  'breaker',
  'product',
  'service',
  'footer',
  'promo',
  'other'
);

CREATE TYPE person_story_role AS ENUM (
  'founder',
  'honored'
);

-- ---------------------------------------------------------------------------
-- Shared trigger: updated_at
-- ---------------------------------------------------------------------------

CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ---------------------------------------------------------------------------
-- Media
-- ---------------------------------------------------------------------------

CREATE TABLE media_assets (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  url             TEXT NOT NULL,
  alt_text        TEXT NOT NULL,
  width           INTEGER,
  height          INTEGER,
  aspect_ratio    NUMERIC(10, 4),
  mime_type       TEXT,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT media_assets_url_not_blank CHECK (BTRIM(url) <> ''),
  CONSTRAINT media_assets_alt_text_not_blank CHECK (BTRIM(alt_text) <> ''),
  CONSTRAINT media_assets_width_positive CHECK (width IS NULL OR width > 0),
  CONSTRAINT media_assets_height_positive CHECK (height IS NULL OR height > 0)
);

CREATE TRIGGER media_assets_set_updated_at
  BEFORE UPDATE ON media_assets
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

COMMENT ON TABLE media_assets IS
  'Images and visuals. Production URLs must not use expiring Figma MCP links (domain validation).';

-- ---------------------------------------------------------------------------
-- Site structure
-- ---------------------------------------------------------------------------

CREATE TABLE pages (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  route           TEXT NOT NULL,
  title           TEXT NOT NULL,
  purpose         TEXT,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT pages_route_unique UNIQUE (route),
  CONSTRAINT pages_route_not_blank CHECK (BTRIM(route) <> ''),
  CONSTRAINT pages_route_allowed CHECK (route IN ('/', '/about', '/gallery')),
  CONSTRAINT pages_title_not_blank CHECK (BTRIM(title) <> '')
);

CREATE TRIGGER pages_set_updated_at
  BEFORE UPDATE ON pages
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE navigation_targets (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  target_type     navigation_target_type NOT NULL,
  value           TEXT NOT NULL,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT navigation_targets_value_not_blank CHECK (BTRIM(value) <> '')
);

CREATE TRIGGER navigation_targets_set_updated_at
  BEFORE UPDATE ON navigation_targets
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE navigation_items (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  label           TEXT NOT NULL,
  target_id       UUID NOT NULL REFERENCES navigation_targets (id) ON DELETE RESTRICT,
  display_order   INTEGER NOT NULL,
  is_active       BOOLEAN NOT NULL DEFAULT TRUE,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT navigation_items_label_unique UNIQUE (label),
  CONSTRAINT navigation_items_label_not_blank CHECK (BTRIM(label) <> ''),
  CONSTRAINT navigation_items_display_order_positive CHECK (display_order > 0),
  CONSTRAINT navigation_items_display_order_unique UNIQUE (display_order)
);

CREATE INDEX navigation_items_target_id_idx ON navigation_items (target_id);

CREATE TRIGGER navigation_items_set_updated_at
  BEFORE UPDATE ON navigation_items
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE call_to_actions (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  label           TEXT NOT NULL,
  target_id       UUID NOT NULL REFERENCES navigation_targets (id) ON DELETE RESTRICT,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT call_to_actions_label_not_blank CHECK (BTRIM(label) <> '')
);

CREATE INDEX call_to_actions_target_id_idx ON call_to_actions (target_id);

CREATE TRIGGER call_to_actions_set_updated_at
  BEFORE UPDATE ON call_to_actions
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- ---------------------------------------------------------------------------
-- Business core
-- ---------------------------------------------------------------------------

CREATE TABLE businesses (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  trade_name      TEXT NOT NULL,
  alternate_name  TEXT,
  monogram        TEXT NOT NULL,
  tagline         TEXT,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT businesses_trade_name_not_blank CHECK (BTRIM(trade_name) <> ''),
  CONSTRAINT businesses_monogram_not_blank CHECK (BTRIM(monogram) <> '')
);

CREATE TRIGGER businesses_set_updated_at
  BEFORE UPDATE ON businesses
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE brand_identities (
  id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id             UUID NOT NULL UNIQUE REFERENCES businesses (id) ON DELETE CASCADE,
  display_font            TEXT NOT NULL,
  body_font               TEXT NOT NULL,
  primary_accent_color    CHAR(7) NOT NULL,
  registered_mark         TEXT,
  created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT brand_identities_display_font_not_blank CHECK (BTRIM(display_font) <> ''),
  CONSTRAINT brand_identities_body_font_not_blank CHECK (BTRIM(body_font) <> ''),
  CONSTRAINT brand_identities_accent_hex CHECK (primary_accent_color ~ '^#[0-9A-Fa-f]{6}$')
);

CREATE TRIGGER brand_identities_set_updated_at
  BEFORE UPDATE ON brand_identities
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE business_locations (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id     UUID NOT NULL UNIQUE REFERENCES businesses (id) ON DELETE CASCADE,
  city            TEXT NOT NULL,
  state           CHAR(2) NOT NULL,
  display_label   TEXT NOT NULL,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT business_locations_city_not_blank CHECK (BTRIM(city) <> ''),
  CONSTRAINT business_locations_state_format CHECK (state ~ '^[A-Z]{2}$'),
  CONSTRAINT business_locations_display_label_not_blank CHECK (BTRIM(display_label) <> '')
);

CREATE TRIGGER business_locations_set_updated_at
  BEFORE UPDATE ON business_locations
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE contact_channels (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id     UUID NOT NULL REFERENCES businesses (id) ON DELETE CASCADE,
  channel_type    contact_channel_type NOT NULL,
  placement       contact_channel_placement NOT NULL,
  value           TEXT NOT NULL,
  is_active       BOOLEAN NOT NULL DEFAULT TRUE,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT contact_channels_value_not_blank CHECK (BTRIM(value) <> ''),
  CONSTRAINT contact_channels_business_placement_unique UNIQUE (business_id, channel_type, placement)
);

CREATE INDEX contact_channels_business_id_idx ON contact_channels (business_id);

CREATE TRIGGER contact_channels_set_updated_at
  BEFORE UPDATE ON contact_channels
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- ---------------------------------------------------------------------------
-- People & brand story
-- ---------------------------------------------------------------------------

CREATE TABLE people (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name            TEXT NOT NULL,
  role_title      TEXT,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT people_name_not_blank CHECK (BTRIM(name) <> '')
);

CREATE TRIGGER people_set_updated_at
  BEFORE UPDATE ON people
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE brand_stories (
  id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id             UUID NOT NULL UNIQUE REFERENCES businesses (id) ON DELETE CASCADE,
  founder_id              UUID NOT NULL REFERENCES people (id) ON DELETE RESTRICT,
  founding_reason         TEXT NOT NULL,
  origin_narrative        TEXT NOT NULL,
  growth_narrative        TEXT NOT NULL,
  legacy_brand_reference  TEXT,
  portrait_media_id       UUID REFERENCES media_assets (id) ON DELETE SET NULL,
  created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT brand_stories_founding_reason_not_blank CHECK (BTRIM(founding_reason) <> ''),
  CONSTRAINT brand_stories_origin_not_blank CHECK (BTRIM(origin_narrative) <> ''),
  CONSTRAINT brand_stories_growth_not_blank CHECK (BTRIM(growth_narrative) <> '')
);

CREATE INDEX brand_stories_founder_id_idx ON brand_stories (founder_id);
CREATE INDEX brand_stories_portrait_media_id_idx ON brand_stories (portrait_media_id);

CREATE TRIGGER brand_stories_set_updated_at
  BEFORE UPDATE ON brand_stories
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE brand_story_people (
  brand_story_id  UUID NOT NULL REFERENCES brand_stories (id) ON DELETE CASCADE,
  person_id       UUID NOT NULL REFERENCES people (id) ON DELETE RESTRICT,
  story_role      person_story_role NOT NULL,
  display_order   INTEGER NOT NULL DEFAULT 1,

  PRIMARY KEY (brand_story_id, person_id),
  CONSTRAINT brand_story_people_display_order_positive CHECK (display_order > 0)
);

CREATE INDEX brand_story_people_person_id_idx ON brand_story_people (person_id);

-- ---------------------------------------------------------------------------
-- Catalog (display-only — BR-001, BR-002, BR-003)
-- ---------------------------------------------------------------------------

CREATE TABLE product_categories (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name            TEXT NOT NULL,
  ui_label        TEXT NOT NULL,
  slug            TEXT NOT NULL,
  display_order   INTEGER NOT NULL DEFAULT 1,
  is_active       BOOLEAN NOT NULL DEFAULT TRUE,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT product_categories_name_unique UNIQUE (name),
  CONSTRAINT product_categories_slug_unique UNIQUE (slug),
  CONSTRAINT product_categories_name_not_blank CHECK (BTRIM(name) <> ''),
  CONSTRAINT product_categories_ui_label_not_blank CHECK (BTRIM(ui_label) <> ''),
  CONSTRAINT product_categories_slug_not_blank CHECK (BTRIM(slug) <> '')
);

CREATE TRIGGER product_categories_set_updated_at
  BEFORE UPDATE ON product_categories
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE products (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  category_id     UUID NOT NULL REFERENCES product_categories (id) ON DELETE RESTRICT,
  name            TEXT NOT NULL,
  price_amount    NUMERIC(10, 2) NOT NULL,
  price_currency  CHAR(3) NOT NULL DEFAULT 'USD',
  unit_label      TEXT NOT NULL DEFAULT 'Bunch',
  image_id        UUID NOT NULL REFERENCES media_assets (id) ON DELETE RESTRICT,
  display_order   INTEGER NOT NULL,
  is_active       BOOLEAN NOT NULL DEFAULT TRUE,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT products_category_name_unique UNIQUE (category_id, name),
  CONSTRAINT products_name_not_blank CHECK (BTRIM(name) <> ''),
  CONSTRAINT products_price_amount_positive CHECK (price_amount > 0),
  CONSTRAINT products_price_currency_format CHECK (price_currency ~ '^[A-Z]{3}$'),
  CONSTRAINT products_unit_label_not_blank CHECK (BTRIM(unit_label) <> ''),
  CONSTRAINT products_display_order_positive CHECK (display_order > 0),
  CONSTRAINT products_category_display_order_unique UNIQUE (category_id, display_order)
);

CREATE INDEX products_category_id_idx ON products (category_id);
CREATE INDEX products_image_id_idx ON products (image_id);
CREATE INDEX products_active_display_idx ON products (category_id, display_order) WHERE is_active = TRUE;

CREATE TRIGGER products_set_updated_at
  BEFORE UPDATE ON products
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

COMMENT ON TABLE products IS
  'Browsable catalog items. Display-only; no cart or checkout (BR-001).';

-- ---------------------------------------------------------------------------
-- Services (BR-013 — fixed trio; page-specific copy via service_presentations)
-- ---------------------------------------------------------------------------

CREATE TABLE services (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  slug            TEXT NOT NULL,
  title           TEXT NOT NULL,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT services_slug_unique UNIQUE (slug),
  CONSTRAINT services_title_unique UNIQUE (title),
  CONSTRAINT services_slug_not_blank CHECK (BTRIM(slug) <> ''),
  CONSTRAINT services_title_not_blank CHECK (BTRIM(title) <> '')
);

CREATE TRIGGER services_set_updated_at
  BEFORE UPDATE ON services
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE service_presentations (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  service_id      UUID NOT NULL REFERENCES services (id) ON DELETE CASCADE,
  page_id         UUID NOT NULL REFERENCES pages (id) ON DELETE CASCADE,
  description     TEXT NOT NULL,
  display_order   INTEGER,
  image_id        UUID REFERENCES media_assets (id) ON DELETE SET NULL,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT service_presentations_service_page_unique UNIQUE (service_id, page_id),
  CONSTRAINT service_presentations_description_not_blank CHECK (BTRIM(description) <> ''),
  CONSTRAINT service_presentations_display_order_positive CHECK (display_order IS NULL OR display_order > 0),
  CONSTRAINT service_presentations_home_order_unique UNIQUE (page_id, display_order)
);

CREATE INDEX service_presentations_service_id_idx ON service_presentations (service_id);
CREATE INDEX service_presentations_page_id_idx ON service_presentations (page_id);
CREATE INDEX service_presentations_image_id_idx ON service_presentations (image_id);

CREATE TRIGGER service_presentations_set_updated_at
  BEFORE UPDATE ON service_presentations
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

COMMENT ON TABLE service_presentations IS
  'Per-page service copy. Home uses display_order 1–3 (BR-014); Gallery uses extended copy (BR-015).';

-- ---------------------------------------------------------------------------
-- Promotions (informational only — BR-004, BR-005)
-- ---------------------------------------------------------------------------

CREATE TABLE promotions (
  id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id         UUID NOT NULL REFERENCES businesses (id) ON DELETE CASCADE,
  badge_label         TEXT NOT NULL,
  offer_text          TEXT NOT NULL,
  qualifier_label     TEXT,
  discount_percent    NUMERIC(5, 2),
  placement           TEXT NOT NULL DEFAULT 'home_hero',
  is_active           BOOLEAN NOT NULL DEFAULT TRUE,
  starts_at           TIMESTAMPTZ,
  ends_at             TIMESTAMPTZ,
  created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT promotions_badge_label_not_blank CHECK (BTRIM(badge_label) <> ''),
  CONSTRAINT promotions_offer_text_not_blank CHECK (BTRIM(offer_text) <> ''),
  CONSTRAINT promotions_placement_not_blank CHECK (BTRIM(placement) <> ''),
  CONSTRAINT promotions_discount_percent_range CHECK (
    discount_percent IS NULL OR (discount_percent >= 0 AND discount_percent <= 100)
  ),
  CONSTRAINT promotions_date_range_valid CHECK (
    starts_at IS NULL OR ends_at IS NULL OR starts_at <= ends_at
  )
);

CREATE UNIQUE INDEX promotions_one_active_home_hero_idx
  ON promotions (business_id, placement)
  WHERE is_active = TRUE AND placement = 'home_hero';

CREATE INDEX promotions_business_id_idx ON promotions (business_id);

CREATE TRIGGER promotions_set_updated_at
  BEFORE UPDATE ON promotions
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

COMMENT ON TABLE promotions IS
  'Informational offers only. No promo code or redemption (BR-004). Home hero placement only (BR-005).';

-- ---------------------------------------------------------------------------
-- Page content sections
-- ---------------------------------------------------------------------------

CREATE TABLE content_sections (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  page_id         UUID NOT NULL REFERENCES pages (id) ON DELETE CASCADE,
  section_key     TEXT NOT NULL,
  display_order   INTEGER NOT NULL,
  eyebrow         TEXT,
  headline        TEXT,
  body            TEXT,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT content_sections_page_key_unique UNIQUE (page_id, section_key),
  CONSTRAINT content_sections_section_key_not_blank CHECK (BTRIM(section_key) <> ''),
  CONSTRAINT content_sections_display_order_positive CHECK (display_order > 0),
  CONSTRAINT content_sections_page_display_order_unique UNIQUE (page_id, display_order)
);

CREATE INDEX content_sections_page_id_idx ON content_sections (page_id);

CREATE TRIGGER content_sections_set_updated_at
  BEFORE UPDATE ON content_sections
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE content_section_media (
  content_section_id  UUID NOT NULL REFERENCES content_sections (id) ON DELETE CASCADE,
  media_asset_id      UUID NOT NULL REFERENCES media_assets (id) ON DELETE RESTRICT,
  media_role          media_role NOT NULL DEFAULT 'other',
  display_order       INTEGER NOT NULL DEFAULT 1,

  PRIMARY KEY (content_section_id, media_asset_id),
  CONSTRAINT content_section_media_display_order_positive CHECK (display_order > 0),
  CONSTRAINT content_section_media_section_order_unique UNIQUE (content_section_id, display_order)
);

CREATE INDEX content_section_media_media_asset_id_idx ON content_section_media (media_asset_id);

CREATE TABLE content_section_call_to_actions (
  content_section_id  UUID NOT NULL REFERENCES content_sections (id) ON DELETE CASCADE,
  call_to_action_id   UUID NOT NULL REFERENCES call_to_actions (id) ON DELETE RESTRICT,
  display_order       INTEGER NOT NULL DEFAULT 1,

  PRIMARY KEY (content_section_id, call_to_action_id),
  CONSTRAINT content_section_cta_display_order_positive CHECK (display_order > 0)
);

CREATE INDEX content_section_cta_cta_id_idx ON content_section_call_to_actions (call_to_action_id);

-- ---------------------------------------------------------------------------
-- Referential integrity: navigation internal routes must resolve to pages
-- ---------------------------------------------------------------------------

CREATE OR REPLACE FUNCTION validate_internal_navigation_target()
RETURNS TRIGGER AS $$
BEGIN
  IF NEW.target_type = 'internal_route' THEN
    IF NOT EXISTS (SELECT 1 FROM pages WHERE route = NEW.value) THEN
      RAISE EXCEPTION 'internal_route target % does not match any page.route', NEW.value;
    END IF;
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER navigation_targets_validate_internal_route
  BEFORE INSERT OR UPDATE ON navigation_targets
  FOR EACH ROW EXECUTE FUNCTION validate_internal_navigation_target();

-- ---------------------------------------------------------------------------
-- Seed reference data (from domain-model.md / UI specs)
-- Replace placeholder media URLs and contact values before production (BR-008).
-- ---------------------------------------------------------------------------

-- Pages
INSERT INTO pages (id, route, title, purpose) VALUES
  ('a0000001-0000-4000-8000-000000000001', '/',       'Home',    'Landing, services overview, promo'),
  ('a0000001-0000-4000-8000-000000000002', '/about',  'ABOUT',   'Brand story, founder, consultation CTA'),
  ('a0000001-0000-4000-8000-000000000003', '/gallery','Gallery', 'Product catalog, services detail, CTA');

-- Navigation targets
INSERT INTO navigation_targets (id, target_type, value) VALUES
  ('b0000001-0000-4000-8000-000000000001', 'internal_route', '/gallery'),
  ('b0000001-0000-4000-8000-000000000002', 'internal_route', '/about'),
  ('b0000001-0000-4000-8000-000000000003', 'mailto',         'hello@figma.com'),
  ('b0000001-0000-4000-8000-000000000004', 'internal_route', '/'),
  ('b0000001-0000-4000-8000-000000000005', 'external_url',   'https://figma.com/sites');

-- Navigation items (BR-020)
INSERT INTO navigation_items (id, label, target_id, display_order) VALUES
  ('c0000001-0000-4000-8000-000000000001', 'Gallery', 'b0000001-0000-4000-8000-000000000001', 1),
  ('c0000001-0000-4000-8000-000000000002', 'About',   'b0000001-0000-4000-8000-000000000002', 2),
  ('c0000001-0000-4000-8000-000000000003', 'Contact', 'b0000001-0000-4000-8000-000000000003', 3);

-- CTAs
INSERT INTO call_to_actions (id, label, target_id) VALUES
  ('d0000001-0000-4000-8000-000000000001', 'ABOUT US',             'b0000001-0000-4000-8000-000000000002'),
  ('d0000001-0000-4000-8000-000000000002', 'BOOK A CONSULTATION',  'b0000001-0000-4000-8000-000000000005');

-- Business
INSERT INTO businesses (id, trade_name, alternate_name, monogram, tagline) VALUES
  (
    'e0000001-0000-4000-8000-000000000001',
    'Our Blooms®',
    'Bloom & Co.',
    'OB.',
    'help you find your floral story'
  );

INSERT INTO brand_identities (business_id, display_font, body_font, primary_accent_color, registered_mark) VALUES
  ('e0000001-0000-4000-8000-000000000001', 'Caprasimo', 'Outfit', '#FFC800', '®');

INSERT INTO business_locations (business_id, city, state, display_label) VALUES
  ('e0000001-0000-4000-8000-000000000001', 'Miami', 'FL', 'Miami, FL');

INSERT INTO contact_channels (business_id, channel_type, placement, value) VALUES
  ('e0000001-0000-4000-8000-000000000001', 'email',        'nav',    'hello@figma.com'),
  ('e0000001-0000-4000-8000-000000000001', 'external_url', 'footer', 'https://figma.com/sites');

-- People
INSERT INTO people (id, name, role_title) VALUES
  ('f0000001-0000-4000-8000-000000000001', 'Lily Smith', 'Owner'),
  ('f0000001-0000-4000-8000-000000000002', 'Teresa',     NULL),
  ('f0000001-0000-4000-8000-000000000003', 'Beth',       NULL);

-- Placeholder media for seed (replace URLs in production)
INSERT INTO media_assets (id, url, alt_text) VALUES
  ('10000001-0000-4000-8000-000000000001', 'https://placeholder.local/rose-hero.jpg',       'Rose'),
  ('10000001-0000-4000-8000-000000000002', 'https://placeholder.local/carousel-01.jpg',     'Pink roses'),
  ('10000001-0000-4000-8000-000000000003', 'https://placeholder.local/carousel-02.jpg',     'White rose'),
  ('10000001-0000-4000-8000-000000000004', 'https://placeholder.local/carousel-03.jpg',     'Pink roses'),
  ('10000001-0000-4000-8000-000000000005', 'https://placeholder.local/carousel-04.jpg',     'White tulips'),
  ('10000001-0000-4000-8000-000000000006', 'https://placeholder.local/carousel-05.jpg',     'Orchid'),
  ('10000001-0000-4000-8000-000000000007', 'https://placeholder.local/feature-purple.jpg',  'Purple flowers'),
  ('10000001-0000-4000-8000-000000000008', 'https://placeholder.local/footer-orange.jpg',   'Orange flower'),
  ('10000001-0000-4000-8000-000000000009', 'https://placeholder.local/portrait-lily.jpg',   'Person carrying flowers'),
  ('10000001-0000-4000-8000-000000000010', 'https://placeholder.local/product-dawn.jpg',    'Sun flowers'),
  ('10000001-0000-4000-8000-000000000011', 'https://placeholder.local/product-solstice.jpg','Bouquet of lilies and carnations'),
  ('10000001-0000-4000-8000-000000000012', 'https://placeholder.local/product-whisper.jpg', 'Bouquet of tulips'),
  ('10000001-0000-4000-8000-000000000013', 'https://placeholder.local/product-clarity.jpg', 'Pink flowers'),
  ('10000001-0000-4000-8000-000000000014', 'https://placeholder.local/product-river.jpg',   'Bouquet of peonies'),
  ('10000001-0000-4000-8000-000000000015', 'https://placeholder.local/product-moonlit.jpg', 'Bouquet of lilies and carnations'),
  ('10000001-0000-4000-8000-000000000016', 'https://placeholder.local/product-ember.jpg',   'White tulips'),
  ('10000001-0000-4000-8000-000000000017', 'https://placeholder.local/product-skyline.jpg', 'Purple flower'),
  ('10000001-0000-4000-8000-000000000018', 'https://placeholder.local/product-still.jpg',   'Pink tulip');

INSERT INTO brand_stories (
  business_id,
  founder_id,
  founding_reason,
  origin_narrative,
  growth_narrative,
  legacy_brand_reference,
  portrait_media_id
) VALUES (
  'e0000001-0000-4000-8000-000000000001',
  'f0000001-0000-4000-8000-000000000001',
  'Our Blooms was founded in honor of Lily Smith''s loving aunts, Teresa and Beth.',
  'Lily''s journey with flowers began in the heart of Oregon, amidst the flourishing fields of her aunts'' flower farm.',
  'From humble beginnings, Bloom&Co has grown into a beloved local destination, known for its artistic arrangements, personal service, and commitment to quality.',
  'Bloom & Co.',
  '10000001-0000-4000-8000-000000000009'
);

INSERT INTO brand_story_people (brand_story_id, person_id, story_role, display_order) VALUES
  ((SELECT id FROM brand_stories WHERE business_id = 'e0000001-0000-4000-8000-000000000001'),
   'f0000001-0000-4000-8000-000000000001', 'founder', 1),
  ((SELECT id FROM brand_stories WHERE business_id = 'e0000001-0000-4000-8000-000000000001'),
   'f0000001-0000-4000-8000-000000000002', 'honored', 1),
  ((SELECT id FROM brand_stories WHERE business_id = 'e0000001-0000-4000-8000-000000000001'),
   'f0000001-0000-4000-8000-000000000003', 'honored', 2);

INSERT INTO promotions (
  business_id, badge_label, offer_text, qualifier_label, discount_percent, placement, is_active
) VALUES (
  'e0000001-0000-4000-8000-000000000001',
  'New',
  '10% Off Your First Order',
  'Special',
  10.00,
  'home_hero',
  TRUE
);

INSERT INTO product_categories (id, name, ui_label, slug, display_order) VALUES
  ('20000001-0000-4000-8000-000000000001', 'Seasonal Arrangements', 'SEASONAL ARRANGEMENTS', 'seasonal-arrangements', 1);

INSERT INTO products (category_id, name, price_amount, unit_label, image_id, display_order) VALUES
  ('20000001-0000-4000-8000-000000000001', 'Dawn Bloom',       55.00,  'Bunch', '10000001-0000-4000-8000-000000000010', 1),
  ('20000001-0000-4000-8000-000000000001', 'Solstice Stems',   30.00,  'Bunch', '10000001-0000-4000-8000-000000000011', 2),
  ('20000001-0000-4000-8000-000000000001', 'Whisper GreenS',  120.00,  'Bunch', '10000001-0000-4000-8000-000000000012', 3),
  ('20000001-0000-4000-8000-000000000001', 'Clarity PetalS',   55.00,  'Bunch', '10000001-0000-4000-8000-000000000013', 4),
  ('20000001-0000-4000-8000-000000000001', 'River Stone',      30.00,  'Bunch', '10000001-0000-4000-8000-000000000014', 5),
  ('20000001-0000-4000-8000-000000000001', 'Moonlit Meadow',  120.00,  'Bunch', '10000001-0000-4000-8000-000000000015', 6),
  ('20000001-0000-4000-8000-000000000001', 'Ember Leaf',       55.00,  'Bunch', '10000001-0000-4000-8000-000000000016', 7),
  ('20000001-0000-4000-8000-000000000001', 'Skyline Bloom',    75.00,  'Bunch', '10000001-0000-4000-8000-000000000017', 8),
  ('20000001-0000-4000-8000-000000000001', 'Still Waters',    250.00,  'Bunch', '10000001-0000-4000-8000-000000000018', 9);

INSERT INTO services (id, slug, title) VALUES
  ('30000001-0000-4000-8000-000000000001', 'floral-installations',       'FLORAL INSTALLATIONS'),
  ('30000001-0000-4000-8000-000000000002', 'native-plant-arrangements',  'NATIVE PLANT ARRANGEMENTS'),
  ('30000001-0000-4000-8000-000000000003', 'custom-floral-concepts',     'CUSTOM FLORAL CONCEPTS');

INSERT INTO service_presentations (service_id, page_id, description, display_order) VALUES
  ('30000001-0000-4000-8000-000000000001', 'a0000001-0000-4000-8000-000000000001',
   'Living art for homes, businesses, and events.', 1),
  ('30000001-0000-4000-8000-000000000002', 'a0000001-0000-4000-8000-000000000001',
   'Whether it''s a private retreat or a public space, we craft floral experiences that bloom beyond expectations.', 2),
  ('30000001-0000-4000-8000-000000000003', 'a0000001-0000-4000-8000-000000000001',
   'Your vision, our blooms. We build arrangements that are both personal and exquisitely simple.', 3),
  ('30000001-0000-4000-8000-000000000001', 'a0000001-0000-4000-8000-000000000003',
   'We create clean, contemporary designs that elevate any environment, from intimate gatherings to grand events.', NULL),
  ('30000001-0000-4000-8000-000000000002', 'a0000001-0000-4000-8000-000000000003',
   'Our selection of locally sourced flora brings natural resilience and effortless elegance to your home.', NULL),
  ('30000001-0000-4000-8000-000000000003', 'a0000001-0000-4000-8000-000000000003',
   'Your vision, our blooms. We build arrangements that are both personal and exquisitely simple.', NULL);

-- Home content sections
INSERT INTO content_sections (page_id, section_key, display_order, eyebrow, headline, body) VALUES
  ('a0000001-0000-4000-8000-000000000001', 'hero', 1, NULL, NULL, NULL),
  ('a0000001-0000-4000-8000-000000000001', 'who-we-are', 2,
   'Who We Are',
   'We''re Our Blooms® and we''re here to help you find your floral story.',
   NULL),
  ('a0000001-0000-4000-8000-000000000001', 'carousel', 3, NULL, NULL, NULL),
  ('a0000001-0000-4000-8000-000000000001', 'what-we-do', 4,
   NULL,
   'What We Do',
   'We bring a touch of that simple magic into your world.'),
  ('a0000001-0000-4000-8000-000000000001', 'feature-image', 5, NULL, NULL, NULL),
  ('a0000001-0000-4000-8000-000000000001', 'work-with-us', 6,
   'Work with us',
   'Discover how we can add a touch of natural beauty to your next event.',
   NULL),
  ('a0000001-0000-4000-8000-000000000002', 'page-header', 1, NULL, 'ABOUT', NULL),
  ('a0000001-0000-4000-8000-000000000002', 'our-story', 2,
   'Our story',
   'Our Blooms was founded in honor of Lily Smith''s loving aunts, Teresa and Beth.',
   NULL),
  ('a0000001-0000-4000-8000-000000000003', 'page-header', 1, NULL, 'Gallery', NULL),
  ('a0000001-0000-4000-8000-000000000003', 'seasonal-arrangements', 2, 'SEASONAL ARRANGEMENTS', NULL, NULL),
  ('a0000001-0000-4000-8000-000000000003', 'services', 3, 'Services', NULL, NULL),
  ('a0000001-0000-4000-8000-000000000003', 'work-with-us', 4,
   'Work with us',
   'Discover how we can add a touch of natural beauty to your next event.',
   NULL);

-- Link CTAs to sections
INSERT INTO content_section_call_to_actions (content_section_id, call_to_action_id, display_order)
SELECT cs.id, 'd0000001-0000-4000-8000-000000000001', 1
FROM content_sections cs
WHERE cs.page_id = 'a0000001-0000-4000-8000-000000000001' AND cs.section_key IN ('who-we-are', 'work-with-us');

INSERT INTO content_section_call_to_actions (content_section_id, call_to_action_id, display_order)
SELECT cs.id, 'd0000001-0000-4000-8000-000000000002', 1
FROM content_sections cs
WHERE cs.page_id = 'a0000001-0000-4000-8000-000000000002' AND cs.section_key = 'our-story';

INSERT INTO content_section_call_to_actions (content_section_id, call_to_action_id, display_order)
SELECT cs.id, 'd0000001-0000-4000-8000-000000000001', 1
FROM content_sections cs
WHERE cs.page_id = 'a0000001-0000-4000-8000-000000000003' AND cs.section_key = 'work-with-us';

-- Home carousel media
INSERT INTO content_section_media (content_section_id, media_asset_id, media_role, display_order)
SELECT cs.id, m.id, 'carousel_item', m.ord
FROM content_sections cs
CROSS JOIN (
  VALUES
    ('10000001-0000-4000-8000-000000000002'::uuid, 1),
    ('10000001-0000-4000-8000-000000000003'::uuid, 2),
    ('10000001-0000-4000-8000-000000000004'::uuid, 3),
    ('10000001-0000-4000-8000-000000000005'::uuid, 4),
    ('10000001-0000-4000-8000-000000000006'::uuid, 5)
) AS m(id, ord)
WHERE cs.page_id = 'a0000001-0000-4000-8000-000000000001' AND cs.section_key = 'carousel';
