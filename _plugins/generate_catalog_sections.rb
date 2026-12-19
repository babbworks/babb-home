# Generate product, protocol, and standard section pages from the catalogue,
# and record each entry's section links for the section nav.
#
# This file is the single list of catalogue sections. `_includes/catalog-section-nav.html`
# renders `entry["section_links"]` and never keeps its own list, so every tab the nav
# shows has a page behind it. A section without published material gets a standby
# page (`_includes/section-placeholder.html`) that says so and points to what exists.
module Jekyll
  class CatalogSections < Generator
    safe true
    priority :low

    # Tab order in the section nav. `when` limits a section to entries that set
    # `<section>_path` in _data/catalog.yml; an entry's `sections:` list narrows it further.
    # A `<section>_path` may be an external URL (the tab then links out).
    SECTIONS = [
      { "id" => "design", "label" => "Design" },
      { "id" => "handbook", "label" => "Handbook" },
      { "id" => "visuals", "label" => "Visuals", "when" => "path" },
      { "id" => "videos", "label" => "Videos", "when" => "path" },
      { "id" => "notes", "label" => "Notes" },
      { "id" => "code", "label" => "Code" },
      { "id" => "docs", "label" => "Docs" },
      { "id" => "specification", "label" => "Spec" },
      { "id" => "implementations", "label" => "Implementations", "when" => "path" },
      { "id" => "labs", "label" => "Labs" },
      { "id" => "site", "label" => "Site", "when" => "path" },
    ].freeze

    # Pages generated before sections were unified; still built so their URLs keep
    # working, but not listed in the nav.
    LEGACY = { "implementations" => ->(entry) { entry["family"] != "product" && entry["section_layout"] != "catalog-section" } }.freeze

    def generate(site)
      entries = site.data.dig("catalog", "items") || []
      entries.each do |entry|
        entry["section_links"] = []
        next if entry["section_pages"] == false

        base = entry.fetch("path").gsub(%r{\A/+|/+\z}, "")
        allowed = allowed_sections(entry)
        SECTIONS.each do |section|
          id = section["id"]
          next if allowed && !allowed.include?(id)
          custom = entry["#{id}_path"]
          next if section["when"] == "path" && !custom

          url = custom || "/#{base}/#{id}/"
          standby = false
          unless custom || page_exists?(site, url)
            standby = standby?(entry, id)
            site.pages << build_page(site, entry, base, section, standby)
          end
          entry["section_links"] << { "id" => id, "label" => section["label"], "url" => url, "standby" => standby }
        end

        LEGACY.each do |id, applies|
          next unless applies.call(entry)
          next if allowed && !allowed.include?(id)
          next if entry["#{id}_path"] || page_exists?(site, "/#{base}/#{id}/")

          section = SECTIONS.find { |s| s["id"] == id }
          site.pages << build_page(site, entry, base, section, true)
        end
      end
    end

    private

    # Light entries: `sections: code, docs` in the catalogue keeps only the listed tabs
    # (Start is always present). Without it every section in SECTIONS applies.
    def allowed_sections(entry)
      return nil unless entry["sections"]

      entry["sections"].to_s.split(",").map(&:strip).reject(&:empty?)
    end

    def page_exists?(site, url)
      site.pages.any? { |page| page.url == url || page.url == "#{url}index.html" }
    end

    # Notes always list what exists; Code is useful when it links a repository.
    def standby?(entry, id)
      return false if id == "notes"
      return false if id == "code" && entry["code_url"]

      true
    end

    def build_page(site, entry, base, section, standby)
      id = section["id"]
      page = PageWithoutAFile.new(site, site.source, "#{base}/#{id}", "index.html")
      page.data.merge!(
        "layout" => (entry["section_layout"] == "catalog-section" ? "catalog-section" : "babb-narrative"),
        "title" => "#{entry['name']} · #{section['label']} | Babb",
        "description" => "#{section['label']} for #{entry['name']}.",
        "catalog_id" => entry["id"],
        "catalog_section" => id,
        "section_heading" => section["label"],
        "section_standby" => standby
      )
      page.data["sitemap"] = false if standby
      page.content = id == "notes" ? %({% include notes-section.html %}) : %({% include section-placeholder.html %})
      page
    end
  end
end
