import { describe, it, expect } from 'vitest';
import { parseWxr } from '@nordstolz/core';

const SAMPLE_WXR = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
  xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/"
  xmlns:content="http://purl.org/rss/1.0/modules/content/"
  xmlns:wfw="http://wellformedweb.org/CommentAPI/"
  xmlns:dc="http://purl.org/dc/elements/1.1/"
  xmlns:wp="http://wordpress.org/export/1.2/">
  <channel>
    <title>Test Site</title>
    <link>https://example.com</link>
    <wp:wxr_version>1.2</wp:wxr_version>

    <item>
      <title>Om Oss</title>
      <link>https://example.com/om-oss/</link>
      <pubDate>Mon, 01 Jan 2024 12:00:00 +0000</pubDate>
      <dc:creator><![CDATA[admin]]></dc:creator>
      <content:encoded><![CDATA[<p>Velkommen til vår side.</p>]]></content:encoded>
      <excerpt:encoded><![CDATA[]]></excerpt:encoded>
      <wp:post_id>123</wp:post_id>
      <wp:post_name>om-oss</wp:post_name>
      <wp:post_type>page</wp:post_type>
      <wp:status>publish</wp:status>
    </item>

    <item>
      <title>Tjenester</title>
      <link>https://example.com/tjenester/</link>
      <pubDate>Tue, 02 Jan 2024 12:00:00 +0000</pubDate>
      <dc:creator><![CDATA[admin]]></dc:creator>
      <content:encoded><![CDATA[<h1>Våre tjenester</h1><p>Vi tilbyr mange tjenester.</p>]]></content:encoded>
      <excerpt:encoded><![CDATA[]]></excerpt:encoded>
      <wp:post_id>124</wp:post_id>
      <wp:post_name>tjenester</wp:post_name>
      <wp:post_type>page</wp:post_type>
      <wp:status>publish</wp:status>
    </item>

    <item>
      <title>Test Product</title>
      <wp:post_id>200</wp:post_id>
      <wp:post_name>test-product</wp:post_name>
      <wp:post_type>product</wp:post_type>
      <wp:status>publish</wp:status>
    </item>
  </channel>
</rss>`;

describe('WXR Parser', () => {
  it('should parse WXR XML content', () => {
    const result = parseWxr(SAMPLE_WXR);

    expect(result.siteTitle).toBe('Test Site');
    expect(result.siteUrl).toBe('https://example.com');
  });

  it('should extract only pages, not products', () => {
    const result = parseWxr(SAMPLE_WXR);

    expect(result.pages).toHaveLength(2);
    expect(result.pages.every(p => p.slug !== 'test-product')).toBe(true);
  });

  it('should preserve page slugs', () => {
    const result = parseWxr(SAMPLE_WXR);

    expect(result.pages[0].slug).toBe('om-oss');
    expect(result.pages[1].slug).toBe('tjenester');
  });

  it('should extract page content from CDATA', () => {
    const result = parseWxr(SAMPLE_WXR);

    expect(result.pages[0].content).toContain('Velkommen');
    expect(result.pages[1].content).toContain('Våre tjenester');
  });

  it('should extract page metadata', () => {
    const result = parseWxr(SAMPLE_WXR);

    expect(result.pages[0].id).toBe(123);
    expect(result.pages[0].title).toBe('Om Oss');
    expect(result.pages[0].author).toBe('admin');
    expect(result.pages[0].status).toBe('publish');
  });

  it('should throw on invalid WXR format', () => {
    expect(() => parseWxr('<invalid>xml</invalid>')).toThrow();
  });
});
