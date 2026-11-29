# Run: bundle exec ruby scripts/tests/test_logic_elements.rb
require "kramdown"
require "kramdown-parser-gfm"
require_relative "../../_plugins/lib/logic_elements"

# A minimal harness: minitest is not in the site's bundle.
class Check
  def assert(ok, message = "assertion failed") = ok || raise(message)
  def assert_equal(want, got) = assert(want == got, "expected #{want.inspect}, got #{got.inspect}")
  def assert_includes(text, part) = assert(text.to_s.include?(part), "#{part.inspect} missing from #{text.inspect}")
  def refute_includes(text, part) = assert(!text.to_s.include?(part), "#{part.inspect} present in #{text.inspect}")
  def assert_match(pattern, text) = assert(pattern.match?(text), "#{text.inspect} does not match #{pattern.inspect}")
end

class LogicElementsTest < Check
  def section(id, body, version: "v1", state: nil)
    { "id" => id, "title" => id.capitalize, "version" => version, "state" => state,
      "versions" => %w[v1 v0a], "path" => "_design/x/#{id}.md", "url" => "/x/design/", "body" => body }
  end

  def math(id, extra = "")
    "Before #{id}.\n\n$$\nx_{#{id}} = 1\n$$\n{: ##{id} data-kind=\"math\" data-name=\"#{id}\" #{extra}}\n"
  end

  def collect(*sections) = LogicElements.collect(sections)

  def assert_invalid(pattern, *sections)
    collect(*sections)
    raise "expected #{pattern.inspect} to fail"
  rescue LogicElements::Invalid => error
    assert_match pattern, error.message
  end

  def test_orders_from_primitives_across_sections
    a = section("a", math("late", 'data-from="b-base"') + "\n" + math("own", 'data-from="late"'))
    b = section("b", math("base"))
    assert_equal %w[b-base a-late a-own], collect(a, b).map { |e| e["id"] }
  end

  def test_context_includes_the_following_where_paragraph
    body = "Stated as\n\n$$\ny = x\n$$\n{: #y data-kind=\"math\" data-name=\"Y\"}\n\nwhere $$x$$ is given.\n\nUnrelated.\n"
    element = collect(section("a", body)).first
    assert_includes element["before"], "Stated as"
    assert_includes element["after"], "is given"
    refute_includes element["after"], "Unrelated"
  end

  def test_context_reaches_back_past_tables_and_equations_within_a_subsection
    body = "### One\n\nExplains both.\n\n| a |\n| - |\n| b |\n\n" + "$$\np = 1\n$$\n{: #p data-kind=\"math\" data-name=\"P\"}\n\n$$\nq = 2\n$$\n{: #q data-kind=\"math\" data-name=\"Q\"}\n\n### Two\n\n$$\nr = 3\n$$\n{: #r data-kind=\"math\" data-name=\"R\"}\n"
    found = collect(section("a", body))
    assert_includes found[0]["before"], "Explains both"
    assert_includes found[1]["before"], "Explains both"
    assert_equal "", found[2]["before"]
  end

  def test_unmarked_display_maths_is_listed_last_as_unplaced
    elements = collect(section("a", "Text.\n\n$$\nz = 2\n$$\n\n" + math("marked")))
    assert_equal [true, false], elements.map { |e| e["placed"] }
  end

  def test_open_question_headings_are_elements_with_their_text
    body = "### Open questions\n\n#### Why this?\n{: data-state=\"open\" data-issue=\"7\" data-notes=\"bn-1,bn-2\"}\n\nBecause.\n\n#### And that?\n\nMaybe.\n"
    elements = collect(section("a", body))
    assert_equal ["Why this?", "And that?"], elements.map { |e| e["name"] }
    assert_equal ["open", 7, %w[bn-1 bn-2]], elements.first.values_at("state", "issue", "notes")
    assert_includes elements.first["html"], "Because."
    refute_includes elements.first["html"], "Maybe."
  end

  def test_grammar_and_definition_marks
    body = "A view is a function.\n{: #view data-kind=\"definition\" data-name=\"View\"}\n\n```\nentry = a\n```\n{: #entry data-kind=\"grammar\" data-name=\"Entry\" data-from=\"view\"}\n"
    elements = collect(section("a", body))
    assert_equal %w[definition grammar], elements.map { |e| e["kind"] }
    assert_includes elements.last["html"], "entry = a"
  end

  def test_elements_inherit_section_version_and_state
    element = collect(section("a", math("m"), version: nil, state: "proposed")).first
    assert_equal [nil, "proposed"], element.values_at("version", "state")
  end

  def test_elements_take_the_labels_of_a_marked_subsection
    body = "### Built\n{: data-version=\"v1\"}\n\n" + math("built") + "\n### Studied\n{: data-state=\"open\"}\n\n" + math("studied") + "\n### Plain\n\n" + math("plain")
    found = collect(section("a", body, version: nil, state: "proposed"))
    assert_equal [["v1", nil], [nil, "open"], [nil, "proposed"]], found.map { |e| e.values_at("version", "state") }
  end

  def test_a_lettered_version_is_accepted_and_labelled_by_its_id
    body = "### Built\n{: data-version=\"v0a\"}\n\n" + math("built")
    assert_equal "v0a", collect(section("a", body, version: nil, state: "open")).first["version"]
    html = LogicElements.decorate(%(<h3 id="built" data-version="v0a">Built</h3>), { "id" => "a", "versions" => ["v0a"] })
    assert_includes html, %(<span class="standing standing-version">v0a</span>)
  end

  def test_duplicate_id_fails
    assert_invalid(/a\.md.*duplicate/, section("a", math("m") + "\n" + math("m")))
  end

  def test_unknown_reference_fails
    assert_invalid(/a\.md.*nowhere/, section("a", math("m", 'data-from="nowhere"')))
  end

  def test_cycle_fails
    assert_invalid(/cycle/, section("a", math("p", 'data-from="q"') + "\n" + math("q", 'data-from="p"')))
  end

  def test_unknown_kind_state_and_missing_state_fail
    assert_invalid(/kind/, section("a", "T.\n{: #t data-kind=\"poem\" data-name=\"T\"}\n"))
    assert_invalid(/state/, section("a", math("m", 'data-state="done"')))
    assert_invalid(/version/, section("a", math("m", 'data-version="v9"')))
    assert_invalid(/no version/, section("a", math("m"), version: nil))
  end

  def test_decorate_prefixes_ids_and_adds_labels_and_links
    html = '<h4 id="why" data-state="open" data-issue="7">Why?</h4>'
    out = LogicElements.decorate(html, { "id" => "a", "repo" => "https://github.com/o/r", "note_links" => {} })
    assert_includes out, 'id="a-why"'
    assert_includes out, "standing-open"
    assert_includes out, "https://github.com/o/r/issues/7"
    assert_includes out, "Discuss on GitHub"
  end
end

failed = LogicElementsTest.public_instance_methods(false).grep(/^test_/).count do |name|
  LogicElementsTest.new.public_send(name)
  false
rescue StandardError, ScriptError => error
  puts "FAIL #{name}: #{error.message}"
  true
end
puts "#{LogicElementsTest.public_instance_methods(false).grep(/^test_/).size} tests, #{failed} failed"
exit(failed.zero? ? 0 : 1)
