require "cgi"
require "kramdown"

# Reads marked pieces (maths, logic, grammar, definitions, open questions)
# out of standards Design sections and orders them from primitives.
module LogicElements
  class Invalid < StandardError; end

  KINDS = %w[math logic grammar definition question].freeze
  # Marks that need no entry in the design index's version list.
  PLAIN_VERSIONS = %w[adopted none].freeze
  STATES = %w[open proposed none].freeze

  module_function

  def collect(sections)
    elements = sections.flat_map { |section| from_section(section) }
    ids = {}
    elements.each do |element|
      fail_in(element, "duplicate id #{element['id']}") if ids[element["id"]]
      ids[element["id"]] = element
    end
    elements.each { |element| resolve(element, ids) }
    order(elements, ids)
  end

  def from_section(section)
    document = Kramdown::Document.new(section["body"], input: "GFM", hard_wrap: false)
    blocks = document.root.children.reject { |child| child.type == :blank }
    questions = false
    unmarked = 0
    scope = section
    blocks.each_with_index.filter_map do |block, index|
      if block.type == :header && block.options[:level] == 3
        questions = block.options[:raw_text].strip.casecmp?("Open questions")
        scope = subsection(section, block)
      end
      question = questions && block.type == :header && block.options[:level] == 4
      kind = block.attr["data-kind"] || ("question" if question)
      if kind
        element(scope, document, blocks, index, block, kind)
      elsif block.type == :math && block.options[:category] == :block
        unmarked += 1
        block.attr["id"] ||= "eq-unplaced-#{unmarked}"
        element(scope, document, blocks, index, block, "math", placed: false)
      end
    end
  end

  # A subsection's own version replaces both labels; its own state replaces the state.
  def subsection(section, heading)
    version, state = heading.attr.values_at("data-version", "data-state")
    return section.merge("version" => inherit(version, nil), "state" => inherit(state, nil)) if version

    state ? section.merge("state" => inherit(state, nil)) : section
  end

  def element(section, document, blocks, index, block, kind, placed: true)
    local = block.attr["id"].to_s
    record = {
      "id" => "#{section['id']}-#{local}", "section" => section["id"], "section_title" => section["title"],
      "path" => section["path"], "kind" => kind, "placed" => placed,
      "name" => block.attr["data-name"] || (block.options[:raw_text] if block.type == :header) || "Unnamed equation",
      "version" => inherit(block.attr["data-version"], section["version"]),
      "state" => inherit(block.attr["data-state"], section["state"]),
      "issue" => block.attr["data-issue"]&.to_i,
      "notes" => block.attr["data-notes"].to_s.split(",").map(&:strip),
      "from" => block.attr["data-from"].to_s.split(",").map(&:strip),
      "url" => "#{section['url']}##{section['id']}-#{local}",
    }
    fail_in(record, "element has no id") if local.empty?
    fail_in(record, "unknown kind #{kind}") unless KINDS.include?(kind)
    fail_in(record, "element has no data-name") if placed && record["name"] == "Unnamed equation"
    check_values(record, block, Array(section["versions"]))
    record.merge(content(document, blocks, index, block))
  end

  def inherit(own, inherited)
    value = own || inherited
    value == "none" ? nil : value
  end

  def check_values(record, block, versions)
    version = block.attr["data-version"]
    state = block.attr["data-state"]
    fail_in(record, "unknown version #{version}") if version && !(versions + PLAIN_VERSIONS).include?(version)
    fail_in(record, "unknown state #{state}") if state && !STATES.include?(state)
    fail_in(record, "element with no version must have a state") unless record["version"] || record["state"]
  end

  def content(document, blocks, index, block)
    if block.type == :header
      body = blocks.drop(index + 1).take_while { |other| other.type != :header }
      return { "html" => render(document, body), "before" => "", "after" => "" }
    end
    # The nearest paragraph above, within the same subsection.
    before = blocks.take(index).reverse.take_while { |other| other.type != :header }.find { |other| other.type == :p }
    after = blocks[index + 1]
    prose = %w[math logic grammar].include?(block.attr["data-kind"] || "math")
    before = nil unless prose
    after = nil unless prose && after&.type == :p && text_of(after).lstrip.start_with?("where")
    { "html" => render(document, [block]), "before" => render(document, [before].compact), "after" => render(document, [after].compact) }
  end

  def render(document, blocks)
    return "" if blocks.empty?

    root = Kramdown::Element.new(:root, nil, nil, document.root.options)
    root.children = blocks
    Kramdown::Converter::Html.convert(root, document.options).first.gsub(/ (?:id|data-[a-z]+)="[^"]*"/, "").strip
  end

  def text_of(element)
    return element.value.to_s if element.type == :text

    element.children.map { |child| text_of(child) }.join
  end

  # A reference names an id in its own section, else a full "<section>-<id>".
  def resolve(element, ids)
    element["from"] = element["from"].map do |reference|
      local = "#{element['section']}-#{reference}"
      target = ids.key?(local) ? local : reference
      fail_in(element, "data-from names #{reference}, which is not an element of a published section") unless ids.key?(target)
      target
    end
  end

  def order(elements, ids)
    done = {}
    visiting = {}
    result = []
    visit = lambda do |element|
      next if done[element["id"]]

      fail_in(element, "data-from cycle through #{element['id']}") if visiting[element["id"]]
      visiting[element["id"]] = true
      element["from"].each { |id| visit.call(ids[id]) }
      done[element["id"]] = true
      result << element
    end
    elements.sort_by.with_index { |element, index| [element["placed"] ? 0 : 1, index] }.each { |element| visit.call(element) }
    result
  end

  def fail_in(element, message)
    raise Invalid, "#{element['path']}: #{message}"
  end

  LABELS = { "adopted" => "Adopted draft", "open" => "Open", "proposed" => "Proposed", "superseded" => "Superseded" }.freeze

  # Prefixes anchors with the section id and shows each heading's own labels and links.
  def decorate(html, section)
    prefixed = html.gsub(/(\sid=")/) { "#{Regexp.last_match(1)}#{section['id']}-" }
    prefixed.gsub(%r{<(h[34])([^>]*)>(.*?)</\1>}m) do
      tag, attributes, inner = Regexp.last_match.captures
      values = attributes.scan(/data-(version|state|issue|notes)="([^"]*)"/).to_h
      labels = values.values_at("version", "state").compact.filter_map do |value|
        if Array(section["versions"]).include?(value)
          %( <span class="standing standing-version">#{value}</span>)
        elsif LABELS[value]
          %( <span class="standing standing-#{value}">#{LABELS[value]}</span>)
        end
      end
      "<#{tag}#{attributes}>#{inner}#{labels.join}</#{tag}>#{links(values['issue'], values['notes'].to_s.split(','), section)}"
    end
  end

  def links(issue, notes, section)
    items = []
    items << %(<a href="#{section['repo']}/issues/#{issue.to_i}">Discuss on GitHub</a>) if issue
    notes.each do |id|
      note = section["note_links"][id.strip]
      items << %(<a href="#{note['url']}">#{CGI.escapeHTML(note['title'])}</a>) if note
    end
    items.empty? ? "" : %(<p class="element-links">#{items.join(' ')}</p>)
  end
end
