// SEO helpers: dynamic title/description, canonical, Open Graph + Twitter, and JSON-LD structured data.
export const SITE_URL = "https://zidsys.me";
export const SITE_NAME = "ZIDSYS";
const DEFAULT_IMAGE = "https://images.unsplash.com/photo-1597207837475-ea1f19435b50?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600";

function meta(attr, key, content) {
  let el = document.head.querySelector(`meta[${attr}="${key}"]`);
  if (!el) {
    el = document.createElement("meta");
    el.setAttribute(attr, key);
    document.head.appendChild(el);
  }
  el.setAttribute("content", content || "");
}

function link(rel, href) {
  let el = document.head.querySelector(`link[rel="${rel}"]`);
  if (!el) {
    el = document.createElement("link");
    el.setAttribute("rel", rel);
    document.head.appendChild(el);
  }
  el.setAttribute("href", href);
}

export function setSeo({ title, description, path = "/", image, type = "website" }) {
  const full = title ? `${title} — ${SITE_NAME}` : `${SITE_NAME} — Science & Technology Intelligence`;
  const url = `${SITE_URL}${path}`;
  const img = image || DEFAULT_IMAGE;
  document.title = full;
  if (description) meta("name", "description", description);
  meta("property", "og:site_name", SITE_NAME);
  meta("property", "og:title", full);
  meta("property", "og:description", description || "");
  meta("property", "og:type", type);
  meta("property", "og:url", url);
  meta("property", "og:image", img);
  meta("name", "twitter:card", "summary_large_image");
  meta("name", "twitter:title", full);
  meta("name", "twitter:description", description || "");
  meta("name", "twitter:image", img);
  link("canonical", url);
}

export function setJsonLd(data) {
  const id = "zidsys-jsonld";
  let el = document.getElementById(id);
  if (!el) {
    el = document.createElement("script");
    el.id = id;
    el.type = "application/ld+json";
    document.head.appendChild(el);
  }
  el.textContent = JSON.stringify(data);
}

const PUBLISHER = {
  "@type": "Organization",
  name: SITE_NAME,
  url: SITE_URL,
  logo: { "@type": "ImageObject", url: `${SITE_URL}/logo512.png` },
};

export function articleJsonLd(a) {
  const path = a.is_explained ? `/explained/${a.slug}` : `/discoveries/${a.slug}`;
  const url = `${SITE_URL}${path}`;
  const graph = [
    {
      "@type": "NewsArticle",
      headline: a.title,
      description: a.summary,
      image: a.image_url ? [a.image_url] : undefined,
      datePublished: a.published_at,
      dateModified: a.updated_at || a.published_at,
      articleSection: a.category_name,
      keywords: (a.topics || []).join(", "),
      author: (a.authors && a.authors.length
        ? a.authors.map((n) => ({ "@type": "Person", name: n }))
        : [PUBLISHER]),
      publisher: PUBLISHER,
      mainEntityOfPage: { "@type": "WebPage", "@id": url },
      isBasedOn: a.source_url || undefined,
      isAccessibleForFree: true,
    },
    {
      "@type": "BreadcrumbList",
      itemListElement: [
        { "@type": "ListItem", position: 1, name: "Home", item: SITE_URL },
        { "@type": "ListItem", position: 2, name: a.category_name, item: `${SITE_URL}/science/${a.category_slug}` },
        { "@type": "ListItem", position: 3, name: a.title, item: url },
      ],
    },
  ];
  return { "@context": "https://schema.org", "@graph": graph };
}

export function categoryJsonLd(cat) {
  const url = `${SITE_URL}/science/${cat.slug}`;
  return {
    "@context": "https://schema.org",
    "@graph": [
      { "@type": "CollectionPage", name: `${cat.name} — ${SITE_NAME}`, description: cat.description, url },
      {
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "Home", item: SITE_URL },
          { "@type": "ListItem", position: 2, name: "Topics", item: `${SITE_URL}/topics` },
          { "@type": "ListItem", position: 3, name: cat.name, item: url },
        ],
      },
    ],
  };
}

export function homeJsonLd() {
  return {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "Organization",
        name: SITE_NAME,
        url: SITE_URL,
        logo: `${SITE_URL}/logo512.png`,
        description: "Science & Technology Intelligence platform.",
      },
      {
        "@type": "WebSite",
        name: SITE_NAME,
        url: SITE_URL,
        potentialAction: {
          "@type": "SearchAction",
          target: { "@type": "EntryPoint", urlTemplate: `${SITE_URL}/search?q={query}` },
          "query-input": "required name=query",
        },
      },
    ],
  };
}
