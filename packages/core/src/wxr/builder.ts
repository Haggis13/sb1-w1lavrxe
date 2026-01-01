import { create } from 'xmlbuilder2';
import type { EnhanceResult, WxrPage, ElementorElement } from '../types';

export interface WxrBuildOptions {
  siteUrl: string;
  siteTitle: string;
}

export interface PageWxrData {
  originalPage: WxrPage;
  enhancedContent: EnhanceResult;
  elementorData: ElementorElement[];
}

export class WxrBuilder {
  private siteUrl: string;
  private siteTitle: string;

  constructor(options: WxrBuildOptions) {
    this.siteUrl = options.siteUrl;
    this.siteTitle = options.siteTitle;
  }

  buildPageWxr(data: PageWxrData): string {
    const { originalPage, enhancedContent, elementorData } = data;
    const elementorJson = JSON.stringify(elementorData);

    const doc = create({ version: '1.0', encoding: 'UTF-8' })
      .ele('rss', {
        version: '2.0',
        'xmlns:excerpt': 'http://wordpress.org/export/1.2/excerpt/',
        'xmlns:content': 'http://purl.org/rss/1.0/modules/content/',
        'xmlns:wfw': 'http://wellformedweb.org/CommentAPI/',
        'xmlns:dc': 'http://purl.org/dc/elements/1.1/',
        'xmlns:wp': 'http://wordpress.org/export/1.2/',
      })
      .ele('channel')
        .ele('title').txt(this.siteTitle).up()
        .ele('link').txt(this.siteUrl).up()
        .ele('description').txt(`Nordstolz Pages Export - ${originalPage.slug}`).up()
        .ele('pubDate').txt(new Date().toUTCString()).up()
        .ele('language').txt('nb-NO').up()
        .ele('wp:wxr_version').txt('1.2').up()
        .ele('wp:base_site_url').txt(this.siteUrl).up()
        .ele('wp:base_blog_url').txt(this.siteUrl).up()
        .ele('generator').txt('Nordstolz Pages Automation 1.0').up()

        // Page item
        .ele('item')
          .ele('title').txt(enhancedContent.title).up()
          .ele('link').txt(`${this.siteUrl}/${originalPage.slug}/`).up()
          .ele('pubDate').txt(originalPage.pubDate || new Date().toUTCString()).up()
          .ele('dc:creator').dat(originalPage.author).up()
          .ele('guid', { isPermaLink: 'false' })
            .txt(`${this.siteUrl}/?page_id=${originalPage.id}`)
          .up()
          .ele('description').up()
          .ele('content:encoded')
            .dat(this.wrapContentHtml(enhancedContent.content))
          .up()
          .ele('excerpt:encoded').dat('').up()
          .ele('wp:post_id').txt(String(originalPage.id)).up()
          .ele('wp:post_date').txt(this.formatWpDate(originalPage.pubDate)).up()
          .ele('wp:post_date_gmt').txt(this.formatWpDate(originalPage.pubDate)).up()
          .ele('wp:post_modified').txt(this.formatWpDate(new Date().toISOString())).up()
          .ele('wp:post_modified_gmt').txt(this.formatWpDate(new Date().toISOString())).up()
          .ele('wp:comment_status').txt('closed').up()
          .ele('wp:ping_status').txt('closed').up()
          .ele('wp:post_name').txt(originalPage.slug).up()
          .ele('wp:status').txt('publish').up()
          .ele('wp:post_parent').txt('0').up()
          .ele('wp:menu_order').txt('0').up()
          .ele('wp:post_type').txt('page').up()
          .ele('wp:post_password').up()
          .ele('wp:is_sticky').txt('0').up()

          // Elementor meta
          .ele('wp:postmeta')
            .ele('wp:meta_key').txt('_elementor_edit_mode').up()
            .ele('wp:meta_value').dat('builder').up()
          .up()
          .ele('wp:postmeta')
            .ele('wp:meta_key').txt('_elementor_template_type').up()
            .ele('wp:meta_value').dat('wp-page').up()
          .up()
          .ele('wp:postmeta')
            .ele('wp:meta_key').txt('_elementor_version').up()
            .ele('wp:meta_value').dat('3.18.0').up()
          .up()
          .ele('wp:postmeta')
            .ele('wp:meta_key').txt('_elementor_data').up()
            .ele('wp:meta_value').dat(elementorJson).up()
          .up()
          .ele('wp:postmeta')
            .ele('wp:meta_key').txt('_elementor_page_settings').up()
            .ele('wp:meta_value').dat('a:0:{}').up()
          .up()

          // Rank Math SEO meta
          .ele('wp:postmeta')
            .ele('wp:meta_key').txt('rank_math_title').up()
            .ele('wp:meta_value').dat(enhancedContent.title).up()
          .up()
          .ele('wp:postmeta')
            .ele('wp:meta_key').txt('rank_math_description').up()
            .ele('wp:meta_value').dat(enhancedContent.metaDescription).up()
          .up()
          .ele('wp:postmeta')
            .ele('wp:meta_key').txt('rank_math_focus_keyword').up()
            .ele('wp:meta_value').dat(enhancedContent.focusKeyword).up()
          .up()
          .ele('wp:postmeta')
            .ele('wp:meta_key').txt('rank_math_robots').up()
            .ele('wp:meta_value').dat('a:1:{i:0;s:5:"index";}').up()
          .up()
          .ele('wp:postmeta')
            .ele('wp:meta_key').txt('rank_math_advanced_robots').up()
            .ele('wp:meta_value').dat('a:3:{s:16:"max-video-preview";s:2:"-1";s:16:"max-image-preview";s:5:"large";s:11:"max-snippet";s:2:"-1";}').up()
          .up()

          // Porto theme meta
          .ele('wp:postmeta')
            .ele('wp:meta_key').txt('porto_page_header').up()
            .ele('wp:meta_value').dat('show').up()
          .up()
          .ele('wp:postmeta')
            .ele('wp:meta_key').txt('porto_page_footer').up()
            .ele('wp:meta_value').dat('show').up()
          .up()
        .up()
      .up()
    .up();

    return doc.end({ prettyPrint: true });
  }

  private wrapContentHtml(content: string): string {
    // Ensure content is wrapped properly for Elementor
    return content;
  }

  private formatWpDate(isoDate: string | undefined): string {
    if (!isoDate) return this.formatWpDate(new Date().toISOString());

    try {
      const date = new Date(isoDate);
      const pad = (n: number) => String(n).padStart(2, '0');

      return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}`;
    } catch {
      return new Date().toISOString().replace('T', ' ').split('.')[0];
    }
  }
}

export function buildPageWxr(options: WxrBuildOptions, data: PageWxrData): string {
  const builder = new WxrBuilder(options);
  return builder.buildPageWxr(data);
}
