require "json"
require_relative "lib/logic_elements"

# Prepares standards Design pages and each standard's logic.json from
# _data/design/<id>.json and _design/<id>/*.md.
module Jekyll
  module DesignMarks
    def design_marks(html, section)
      LogicElements.decorate(html.to_s, section)
    end
  end

  class DesignPages < Generator
    safe true
    priority :low

    def generate(site)
      pages = {}
      (site.data["design"] || {}).each do |id, index|
        entry = Array(site.data.dig("catalog", "items")).find { |item| item["id"] == id }
        raise Errors::FatalException, "_data/design/#{id}.json has no catalogue entry" unless entry

        pages[id] = build(site, id, index, entry)
      end
      site.data["design_pages"] = pages
    end

    private

    def build(site, id, index, entry)
      base = entry.fetch("path").chomp("/")
      route = entry["design_path"] || "#{base}/design/"
      sections = visible_sections(site, id, index, route, base)
      elements = LogicElements.collect(sections)
      result = {
        "sections" => sections.each_with_index.map { |s, n| s.reject { |k, _| k == "body" }.merge("number" => n + 1) },
        "changes" => sections.flat_map { |s| Array(s["changes"]).map { |c| c.merge("id" => s["id"], "title" => s["title"]) } }
                             .sort_by { |c| c["date"] }.reverse.first(12),
        "preview" => site.config["design_preview"] == true,
      }
      return result if elements.empty?

      add_logic(site, base, entry, index, elements)
      result.merge("logic_url" => "#{base}/logic.json")
    rescue LogicElements::Invalid => e
      raise Errors::FatalException, e.message
    end

    def visible_sections(site, id, index, route, base)
      documents = site.collections.fetch("design").docs.to_h { |doc| [doc.relative_path, doc] }
      parts = site.data.fetch("design_schema").fetch("parts").keys
      notes = Array(site.data.dig("telegraph", "posts")).select { |post| post["status"] == "live" && post["section"] == id }
      note_links = notes.to_h { |post| [post["id"], { "title" => post["title"], "url" => "#{base}/notes/#{post['id']}/" }] }
      chosen = index.fetch("sections").filter_map do |section|
        next unless section["published"] || site.config["design_preview"] == true

        path = "_design/#{id}/#{section['id']}.md"
        document = documents[path] or next
        section.merge("path" => path, "url" => route, "body" => document.content, "repo" => index["repo"],
                      "note_links" => note_links, "labels" => labels(section, index["current"]),
                      "versions" => index.fetch("versions").map { |version| version.fetch("id") },
                      "discussion" => LogicElements.links(section["issue"], Array(section["notes"]),
                                                          "repo" => index["repo"], "note_links" => note_links))
      end
      chosen.sort_by.with_index { |section, n| [parts.index(section["part"]), n] }
    end

    def labels(section, current)
      basis = section["basis"] || {}
      why = basis["owner"] ? "Owner's call." : "#{basis['source']}: \u201c#{basis['quote'].to_s.delete('*')}\u201d"
      list = []
      case section["version"]
      when "adopted"
        list << { "class" => "adopted", "text" => "Adopted draft", "basis" => "#{section['draft']}. #{why}" }
      when String
        carried = section["version"] != current
        list << { "class" => "version", "text" => carried ? "#{section['version']} \u27f6" : section["version"],
                  "basis" => carried ? "From #{section['version']}, still holds in #{current}. #{why}" : why }
      end
      if section["state"]
        list << { "class" => section["state"], "text" => section["state"].capitalize,
                  "basis" => section["version"] ? "State: owner's call." : why }
      end
      list
    end

    def add_logic(site, base, entry, index, elements)
      page = PageWithoutAFile.new(site, site.source, base.sub(%r{\A/}, ""), "logic.json")
      page.data.merge!("layout" => nil, "render_with_liquid" => false, "sitemap" => false)
      page.content = JSON.generate("name" => entry["name"], "current" => index["current"], "elements" => elements)
      site.pages << page
    end
  end
end

Liquid::Template.register_filter(Jekyll::DesignMarks)
