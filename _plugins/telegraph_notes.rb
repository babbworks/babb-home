require 'json'
require 'cgi'

module Jekyll
  class TelegraphNotes < Generator
    safe true
    priority :low
    TAGS = %w[p h3 h4 strong em b i u s blockquote pre code ul ol li br hr a].freeze

    def render_node(node)
      return CGI.escapeHTML(node) if node.is_a?(String)
      return '' unless node.is_a?(Hash) && TAGS.include?(node['tag'])
      tag = node['tag']
      if tag == 'pre' && node.dig('children', 0).is_a?(String) && node['children'][0].start_with?("babb-table/1\n")
        begin
          rows = JSON.parse(node['children'][0].split("\n")[1])
          if rows.is_a?(Array) && rows.size <= 200 && rows.all? { |row| row.is_a?(Array) && row.size <= 30 }
            return '<table>' + rows.each_with_index.map { |row, i| '<tr>' + row.map { |cell| "<#{i == 0 ? 'th' : 'td'}>#{CGI.escapeHTML(cell.to_s)}</#{i == 0 ? 'th' : 'td'}>" }.join + '</tr>' }.join + '</table>'
          end
        rescue JSON::ParserError
        end
      end
      return "<#{tag}>" if %w[br hr].include?(tag)
      attrs = ''
      if tag == 'a'
        href = node.dig('attrs', 'href').to_s
        href = "https://telegra.ph#{href}" if href.start_with?('/') && !href.start_with?('//')
        attrs = %( href="#{CGI.escapeHTML(href)}" rel="noopener noreferrer") if href.match?(%r{\Ahttps?://}i)
      end
      "<#{tag}#{attrs}>#{Array(node['children']).map { |child| render_node(child) }.join}</#{tag}>"
    end

    def moved_stub(site, dir, target, title)
      stub = PageWithoutAFile.new(site, site.source, dir, 'index.html')
      stub.data.merge!('layout' => nil, 'sitemap' => false, 'title' => title)
      url = CGI.escapeHTML(site.config['baseurl'].to_s + target)
      stub.content = %(<!doctype html><html lang="en"><head><meta charset="utf-8"><title>#{CGI.escapeHTML(title.to_s)}</title><meta http-equiv="refresh" content="0; url=#{url}"><link rel="canonical" href="#{url}"></head><body><p><a href="#{url}">This note has moved.</a></p></body></html>)
      stub
    end

    def generate(site)
      posts = site.data.dig('telegraph', 'posts') || []
      posts.each do |post|
        section = post['section']
        entry = (site.data.dig('catalog', 'items') || []).find { |item| item['id'] == section }
        next unless post['status'] == 'live' && entry && %w[product standard protocol].include?(entry['family']) && post['id'].to_s.match?(/\Abn-[0-9a-f]{12}\z/)
        file = File.join(site.source, '_telegraph', post['id'], 'page.json')
        next unless File.file?(file)
        snapshot = JSON.parse(File.read(file))
        # Notes live under the entry's own section folder (e.g. /workwarrior/notes/<id>/).
        # Entries whose path is a single page fall back to /products|standards/<id>/.
        fallback = "/#{entry['family'] == 'standard' ? 'standards' : 'products'}/#{entry['id']}/"
        root_path = entry['path'].to_s.end_with?('/') ? entry['path'] : fallback
        base_path = root_path.sub(%r{\A/}, '').sub(%r{/\z}, '')
        # Notes for such entries were first published under the fallback; keep those URLs working.
        site.pages << moved_stub(site, "#{fallback.sub(%r{\A/}, '')}notes/#{post['id']}", "/#{base_path}/notes/#{post['id']}/", post['title']) if root_path != fallback
        page = PageWithoutAFile.new(site, site.source, "#{base_path}/notes/#{post['id']}", 'index.html')
        page.data.merge!('layout' => 'catalog-section', 'title' => post['title'], 'catalog_id' => section, 'catalog_section' => 'notes', 'note_annotation' => true, 'note_post' => { 'id' => post['id'], 'path' => post['telegraph_path'], 'title' => post['title'], 'section' => section, 'tags' => post['tags'] || [], 'date' => post['date'] })
        article = Array(snapshot['content']).map { |node| render_node(node) }.join
        series_label = section == 'stream' && post['series'] == 'creation' ? %(<div class="kicker stream-series-kicker"><span class="k1">Series</span><span>How Stream Was Created</span></div>) : ''
        category = post['category'].to_s
        category_label = { 'research' => 'Research', 'making' => 'Making', 'editorial' => 'Story' }.fetch(category, category.capitalize)
        category_marker = %(<p class="note-category-kicker">#{CGI.escapeHTML(category_label)}</p>)
        page.content = %(<article class="shell stream-article"><div class="stream-article-reading">#{category_marker}#{series_label}<h1>#{CGI.escapeHTML(post['title'].to_s)}</h1><div class="stream-article-body">#{article}</div><p><a href="#{CGI.escapeHTML(post['telegraph_url'].to_s)}">Read on Telegraph</a></p></div></article>)
        site.pages << page
      end
    end
  end
end
