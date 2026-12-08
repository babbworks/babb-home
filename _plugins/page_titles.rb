# jekyll-seo-tag appends the site title to every page title. Titles that already end in
# "| Babb" came out as "Products Babb | BABB", so drop that ending once, here.
module PageTitles
  SUFFIX = /\s*\|\s*Babb(?: Notes)?\s*\z/i

  def self.clean(title)
    title.sub(SUFFIX, "")
  end
end

Jekyll::Hooks.register [:pages, :documents], :pre_render do |page, payload|
  title = page.data["title"]
  next unless title.is_a?(String) && title.match?(PageTitles::SUFFIX)

  page.data["title"] = PageTitles.clean(title)
  payload["page"]["title"] = page.data["title"] if payload["page"].respond_to?(:[]=)
end
