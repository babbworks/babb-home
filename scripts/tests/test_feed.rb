# Which entries /feed.xml carries.
# Run: bundle exec ruby scripts/tests/test_feed.rb
require "jekyll"
require_relative "../../_plugins/notes_index"

# A minimal harness: minitest is not in the site's bundle.
def assert_equal(want, got)
  raise "expected #{want.inspect}, got #{got.inspect}" unless want == got
end

Post = Struct.new(:data, :url, :date)
post = ->(title, date) { Post.new({ "title" => title, "description" => "x" }, "/#{title}.html", Time.utc(*date)) }

notes = [{ "title" => "note", "url" => "/note/", "date" => "2026-11-28", "excerpt" => "n", "section" => "stream", "section_name" => "Stream" },
         { "title" => "older", "url" => "/older/", "date" => "2026-04-01", "excerpt" => "n", "section" => "stream", "section_name" => "Stream" }]
entries = Jekyll::NotesIndex.feed_entries(notes, [post.call("old-batch", [2026, 6, 18]), post.call("new-post", [2026, 12, 2])])

# New site posts join the notes, newest first; the June batch stays out.
assert_equal %w[new-post note older], entries.map { |e| e["title"] }
assert_equal "2026-12-02", entries.first["date"]
assert_equal "/new-post.html", entries.first["url"]
puts "1 tests, 0 failed"
