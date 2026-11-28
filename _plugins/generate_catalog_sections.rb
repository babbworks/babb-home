# Generate shared product, protocol, and standard section shells from the
# catalogue. Section copy remains unfilled until its owner is ready to publish.
module Jekyll
  class CatalogSections < Generator
    safe true
    priority :low

    def generate(site)
      entries = site.data.dig("catalog", "items") || []
      entries.each do |entry|
        next if entry["section_pages"] == false
        base = entry.fetch("path").gsub(%r{\A/+|/+\z}, "")
        universal = entry["section_layout"] == "catalog-section"
        sections = if universal
          %w[design handbook notes code docs specification]
        elsif entry["family"] == "product"
          %w[design handbook notes code]
        else
          %w[design specification implementations notes code]
        end
        sections += %w[labs]
        sections.each do |section|
          next if entry["#{section}_path"]
          dir = "#{base}/#{section}"
          next if site.pages.any? { |page| page.url == "/#{dir}/" || page.url == "/#{dir}/index.html" }

          page = PageWithoutAFile.new(site, site.source, dir, "index.html")
          page.data.merge!(
            "layout" => (universal ? "catalog-section" : "babb-narrative"),
            "title" => "#{entry['name']} · #{section.capitalize} | Babb",
            "description" => "#{section.capitalize} materials for #{entry['name']}.",
            "catalog_id" => entry["id"],
            "catalog_section" => section,
            "section_heading" => (section == "specification" ? "Spec" : section.capitalize)
          )
          page.content = section_content(entry, section)
          site.pages << page
        end
      end
    end

    private

    def section_content(entry, section)
      if entry["section_layout"] == "catalog-section" || section == "labs"
        %({% include section-placeholder.html %})
      elsif section == "notes"
        %(<div class="bn-wrap catalog-section-page"><header class="ww-page-head"><p class="bn-eyebrow">#{entry['name']} · Notes</p><h1>Notes about #{entry['name']}.</h1><p class="bn-deck">Published notes associated with this #{entry['kind'].downcase}.</p></header>{% include catalog-notes.html catalog_id=page.catalog_id %}</div>)
      elsif section == "code"
        if entry["code_url"]
          %(<div class="bn-wrap catalog-section-page"><header class="ww-page-head"><p class="bn-eyebrow">#{entry['name']} · Code</p><h1>Source and implementation.</h1><p class="bn-deck">Code repositories associated with #{entry['name']}.</p><p class="bn-actions"><a class="bn-button bn-button-primary" href="#{entry['code_url']}">Open source repository</a></p></header></div>)
        else
          %(<div class="bn-wrap catalog-section-page"><header class="ww-page-head"><p class="bn-eyebrow">#{entry['name']} · Code</p><h1>Source and implementation.</h1><p class="bn-deck">A source repository has not been linked from this catalogue entry yet.</p></header></div>)
        end
      else
        %(<div class="bn-wrap catalog-section-page"><header class="ww-page-head"><p class="bn-eyebrow">#{entry['name']} · #{section.capitalize}</p><h1>#{entry['name']} #{section.capitalize}.</h1><p class="bn-deck">This section is reserved for #{section} material. Existing technical sources are linked from Docs.</p><p class="bn-actions"><a class="bn-button" href="#{entry['docs_url']}">Open Docs</a></p></header></div>)
      end
    end
  end
end
