import { XMLParser } from 'fast-xml-parser';
import type { WxrPage, WxrParseResult } from '../types';

const WXR_NAMESPACES = {
  wp: 'http://wordpress.org/export/',
  content: 'http://purl.org/rss/1.0/modules/content/',
  dc: 'http://purl.org/dc/elements/1.1/',
  excerpt: 'http://wordpress.org/export/1.2/excerpt/',
};

interface WxrItem {
  title?: string;
  link?: string;
  guid?: string | { '#text': string };
  'dc:creator'?: string;
  pubDate?: string;
  'content:encoded'?: string;
  'excerpt:encoded'?: string;
  'wp:post_id'?: number;
  'wp:post_date'?: string;
  'wp:post_name'?: string;
  'wp:post_type'?: string;
  'wp:status'?: string;
  'wp:postmeta'?: WxrPostMeta | WxrPostMeta[];
}

interface WxrPostMeta {
  'wp:meta_key'?: string;
  'wp:meta_value'?: string;
}

interface WxrChannel {
  title?: string;
  link?: string;
  item?: WxrItem | WxrItem[];
}

interface WxrRss {
  rss?: {
    channel?: WxrChannel;
  };
}

export class WxrParser {
  private parser: XMLParser;

  constructor() {
    this.parser = new XMLParser({
      ignoreAttributes: false,
      attributeNamePrefix: '@_',
      textNodeName: '#text',
      cdataPropName: '__cdata',
      parseTagValue: true,
      trimValues: true,
      processEntities: true,
      htmlEntities: true,
    });
  }

  parse(xmlContent: string): WxrParseResult {
    const parsed = this.parser.parse(xmlContent) as WxrRss;

    if (!parsed.rss?.channel) {
      throw new Error('Invalid WXR format: missing rss/channel structure');
    }

    const channel = parsed.rss.channel;
    const siteTitle = this.extractText(channel.title) || 'Unknown Site';
    const siteUrl = this.extractText(channel.link) || '';

    const items = this.normalizeArray(channel.item);
    const pages = items
      .filter((item) => this.getPostType(item) === 'page')
      .map((item) => this.parsePageItem(item));

    return {
      siteTitle,
      siteUrl,
      pages,
      totalItems: items.length,
    };
  }

  private parsePageItem(item: WxrItem): WxrPage {
    const postMeta = this.parsePostMeta(item['wp:postmeta']);
    const content = this.extractCdata(item['content:encoded']);
    const guid = typeof item.guid === 'object' ? item.guid['#text'] : item.guid || '';

    return {
      id: item['wp:post_id'] || 0,
      title: this.extractText(item.title) || 'Untitled',
      slug: item['wp:post_name'] || this.generateSlug(item.title),
      content,
      excerpt: this.extractCdata(item['excerpt:encoded']),
      status: item['wp:status'] || 'draft',
      author: this.extractText(item['dc:creator']) || 'admin',
      pubDate: item.pubDate || new Date().toISOString(),
      postMeta,
      guid,
    };
  }

  private parsePostMeta(meta: WxrPostMeta | WxrPostMeta[] | undefined): Record<string, string> {
    const result: Record<string, string> = {};

    if (!meta) return result;

    const metaArray = this.normalizeArray(meta);

    for (const m of metaArray) {
      const key = m['wp:meta_key'];
      const value = m['wp:meta_value'];
      if (key && value !== undefined) {
        result[key] = String(value);
      }
    }

    return result;
  }

  private getPostType(item: WxrItem): string {
    return item['wp:post_type'] || 'post';
  }

  private extractText(value: unknown): string {
    if (typeof value === 'string') return value;
    if (typeof value === 'object' && value !== null) {
      if ('#text' in value) return String((value as { '#text': unknown })['#text']);
      if ('__cdata' in value) return String((value as { __cdata: unknown }).__cdata);
    }
    return '';
  }

  private extractCdata(value: unknown): string {
    if (typeof value === 'string') return value;
    if (typeof value === 'object' && value !== null) {
      if ('__cdata' in value) return String((value as { __cdata: unknown }).__cdata);
      if ('#text' in value) return String((value as { '#text': unknown })['#text']);
    }
    return '';
  }

  private normalizeArray<T>(value: T | T[] | undefined): T[] {
    if (!value) return [];
    return Array.isArray(value) ? value : [value];
  }

  private generateSlug(title: unknown): string {
    const text = this.extractText(title);
    return text
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-|-$/g, '');
  }
}

export function parseWxr(xmlContent: string): WxrParseResult {
  const parser = new WxrParser();
  return parser.parse(xmlContent);
}
