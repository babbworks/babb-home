# One list of every live note, whichever section it belongs to and wherever it
# lives. The Notes page, section Notes pages, the footer and /notes/feed.xml all
# read site.data.notes_index, so they cannot disagree about a note's address.
require 'date'

module Jekyll
  class NotesIndex < Generator
    safe true
    # After TelegraphNotes, whose pages give Telegraph notes their local address.
    priority :lowest

    COMPANY = 'company'.freeze
    # Jekyll posts up to this day are an older batch, left out of notes and the feed.
    OLD_POSTS_END = Date.new(2026, 6, 30)

    # What /feed.xml carries: every note, and any site post written since.
    def self.feed_entries(notes, posts)
      added = posts.filter_map do |post|
        date = post.date.to_date
        next unless date > OLD_POSTS_END

        { 'title' => post.data['title'], 'url' => post.url, 'date' => date.iso8601,
          'excerpt' => (post.data['description'] || post.data['dek']).to_s,
          'section' => COMPANY, 'section_name' => 'Company' }
      end
      # Ruby's sort is not stable, so the position settles equal dates.
      (added + notes).each_with_index.sort_by { |e, i| [-e['date'].delete('-').to_i, i] }.map(&:first)
    end

    def generate(site)
      posts = site.data.dig('telegraph', 'posts') || []
      catalog = (site.data.dig('catalog', 'items') || []).to_h { |item| [item['id'], item] }
      sections = site.data.dig('telegraph', 'taxonomy', 'sections') || {}
      categories = (site.data.dig('telegraph', 'taxonomy', 'categories') || []).to_h { |c| [c['id'], c] }
      local = site.pages.each_with_object({}) do |page, found|
        id = page.data.dig('note_post', 'id')
        found[id] = page.url if id
      end

      notes = posts.select { |post| post['status'] == 'live' }.filter_map do |post|
        url = post['source'] == 'native' ? post['local_url'] : (local[post['id']] || post['telegraph_url'])
        next if url.to_s.empty?

        id = post['section'].to_s
        entry = catalog[id]
        date = Date.parse(post['date'].to_s)
        category = categories[post['category']] || {}
        {
          'id' => post['id'], 'title' => post['title'], 'excerpt' => post['excerpt'],
          'date' => date.iso8601, 'day' => date.strftime('%-d %b'), 'long_date' => date.strftime('%-d %b %Y'),
          'month' => date.strftime('%B %Y'), 'url' => url,
          'section' => id,
          'section_name' => entry&.dig('name') || sections.dig(id, 'name') || id.capitalize,
          # Colours follow the header's dots: products green, standards and protocols blue.
          'family' => id == COMPANY ? COMPANY : (entry&.dig('family') == 'product' ? 'product' : 'standard'),
          'category' => category['singular'] || category['name'],
          'category_id' => post['category'].to_s,
          'series' => post['series'].to_s,
          'tags' => Array(post['tags']),
          # Telegraph notes can be read in place on their section's page.
          'path' => post['source'] == 'native' ? '' : post['telegraph_path'].to_s,
          'order' => post['series_order'].to_i
        }
      end

      notes.sort_by! { |n| [-n['date'].delete('-').to_i, -n['order'], n['title'].to_s] }
      site.data['notes_index'] = notes
      site.data['feed_entries'] = self.class.feed_entries(notes, site.posts.docs)
      # One per section, so a section that publishes in batches does not crowd out the rest.
      site.data['notes_latest'] = notes.uniq { |n| n['section'] }
      # Company first, then the busiest sections.
      site.data['notes_sections'] = notes.group_by { |n| n['section'] }.map do |id, rows|
        { 'id' => id, 'name' => rows.first['section_name'], 'family' => rows.first['family'], 'count' => rows.size }
      end.sort_by { |s| [s['id'] == COMPANY ? 0 : 1, -s['count'], s['name']] }
      series = (site.data.dig('telegraph', 'taxonomy', 'series') || [])
      # The filters each section's own Notes page offers: only what it has notes in.
      site.data['notes_filters'] = notes.group_by { |n| n['section'] }.to_h do |id, rows|
        count = ->(key, value) { rows.count { |n| n[key] == value } }
        [id, {
          'categories' => categories.values.filter_map do |c|
            total = count.call('category_id', c['id'])
            { 'id' => c['id'], 'name' => c['name'], 'count' => total } if total.positive?
          end,
          'series' => series.filter_map do |s|
            total = count.call('series', s['id'])
            { 'id' => s['id'], 'name' => s['name'], 'about' => s['description'], 'count' => total } if total.positive?
          end
        }]
      end
    end
  end
end
