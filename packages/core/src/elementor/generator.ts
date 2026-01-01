import { v4 as uuidv4 } from 'uuid';
import type {
  EnhanceResult,
  ElementorElement,
  ElementorContainer,
  ElementorWidget,
  ElementorWidgetType,
} from '../types';
import { getWidget, PORTO_BUTTON_STYLES, PORTO_ICON_SETS } from './porto-widget-map';

function generateId(): string {
  return uuidv4().replace(/-/g, '').substring(0, 8);
}

interface GeneratorOptions {
  usePorto: boolean;
  useHappyAddons: boolean;
  mobileFirst: boolean;
}

const DEFAULT_OPTIONS: GeneratorOptions = {
  usePorto: true,
  useHappyAddons: false,
  mobileFirst: true,
};

export class ElementorGenerator {
  private options: GeneratorOptions;

  constructor(options: Partial<GeneratorOptions> = {}) {
    this.options = { ...DEFAULT_OPTIONS, ...options };
  }

  generate(content: EnhanceResult): ElementorElement[] {
    const elements: ElementorElement[] = [];

    // Process each section from the enhanced content
    for (const section of content.sections) {
      const sectionElement = this.createSection(section, content);
      if (sectionElement) {
        elements.push(sectionElement);
      }
    }

    // Add default sections if missing
    if (!content.sections.some((s) => s.type === 'cta')) {
      elements.push(this.createDefaultCtaSection(content));
    }

    return elements;
  }

  private createSection(
    section: EnhanceResult['sections'][0],
    content: EnhanceResult
  ): ElementorContainer | null {
    switch (section.type) {
      case 'hero':
        return this.createHeroSection(section, content);
      case 'trust':
        return this.createTrustSection(section);
      case 'content':
        return this.createContentSection(section);
      case 'proof':
        return this.createProofSection(section);
      case 'cta':
        return this.createCtaSection(section, content);
      case 'faq':
        return this.createFaqSection(section);
      case 'features':
        return this.createFeaturesSection(section);
      default:
        return this.createGenericSection(section);
    }
  }

  private createContainer(
    settings: Record<string, unknown> = {},
    elements: (ElementorContainer | ElementorWidget)[] = []
  ): ElementorContainer {
    return {
      id: generateId(),
      elType: 'container',
      settings: {
        flex_direction: 'column',
        flex_gap: { column: '20', row: '20', isLinked: true, unit: 'px' },
        content_width: 'boxed',
        padding: {
          top: '60',
          right: '20',
          bottom: '60',
          left: '20',
          unit: 'px',
          isLinked: false,
        },
        padding_mobile: {
          top: '40',
          right: '15',
          bottom: '40',
          left: '15',
          unit: 'px',
          isLinked: false,
        },
        ...settings,
      },
      elements,
    };
  }

  private createWidget(
    widgetType: ElementorWidgetType,
    settings: Record<string, unknown>
  ): ElementorWidget {
    return {
      id: generateId(),
      elType: 'widget',
      widgetType,
      settings,
    };
  }

  private createHeroSection(
    section: EnhanceResult['sections'][0],
    content: EnhanceResult
  ): ElementorContainer {
    const headingWidget = getWidget('ultimateHeading', this.options.usePorto);
    const buttonWidget = getWidget('button', this.options.usePorto);

    const widgets: ElementorWidget[] = [
      this.createWidget(headingWidget, {
        title: content.h1,
        heading_tag: 'h1',
        title_typography_typography: 'custom',
        title_typography_font_size: { size: 48, unit: 'px' },
        title_typography_font_size_mobile: { size: 32, unit: 'px' },
        title_typography_font_weight: '700',
        title_typography_line_height: { size: 1.2, unit: 'em' },
        align: 'center',
        title_color: '#1a1a1a',
      }),
    ];

    if (section.subheading) {
      widgets.push(
        this.createWidget('text-editor', {
          editor: `<p style="font-size: 20px; color: #555; text-align: center;">${section.subheading}</p>`,
          typography_typography: 'custom',
          typography_font_size: { size: 20, unit: 'px' },
          typography_font_size_mobile: { size: 16, unit: 'px' },
          text_color: '#555555',
          align: 'center',
        })
      );
    }

    // Hero CTA buttons
    const buttonContainer = this.createContainer(
      {
        flex_direction: 'row',
        flex_direction_mobile: 'column',
        flex_justify_content: 'center',
        flex_gap: { column: '15', row: '15', isLinked: true, unit: 'px' },
        padding: { top: '20', right: '0', bottom: '0', left: '0', unit: 'px', isLinked: false },
      },
      [
        this.createWidget(buttonWidget, {
          text: 'Kontakt oss',
          link: { url: '#kontakt', is_external: false },
          ...PORTO_BUTTON_STYLES.primary,
          align: 'center',
        }),
        this.createWidget(buttonWidget, {
          text: 'Les mer',
          link: { url: '#tjenester', is_external: false },
          ...PORTO_BUTTON_STYLES.outline,
          align: 'center',
        }),
      ]
    );

    return this.createContainer(
      {
        background_background: 'gradient',
        background_color: '#f8f9fa',
        background_color_b: '#ffffff',
        padding: {
          top: '100',
          right: '20',
          bottom: '100',
          left: '20',
          unit: 'px',
          isLinked: false,
        },
        padding_mobile: {
          top: '60',
          right: '15',
          bottom: '60',
          left: '15',
          unit: 'px',
          isLinked: false,
        },
      },
      [...widgets, buttonContainer]
    );
  }

  private createTrustSection(section: EnhanceResult['sections'][0]): ElementorContainer {
    const iconBoxWidget = getWidget('iconBox', this.options.usePorto);
    const icons = PORTO_ICON_SETS.trust;

    const items = section.items || ['Kvalitetsgaranti', 'Erfarne eksperter', 'Rask levering', 'Trygg betaling'];

    const trustItems = items.slice(0, 4).map((item, index) =>
      this.createWidget(iconBoxWidget, {
        selected_icon: { value: icons[index % icons.length], library: 'fa-solid' },
        title_text: item,
        title_size: 'h4',
        icon_color: '#0056b3',
        title_color: '#1a1a1a',
        position: 'top',
        title_typography_typography: 'custom',
        title_typography_font_size: { size: 16, unit: 'px' },
        title_typography_font_weight: '600',
      })
    );

    const innerContainer = this.createContainer(
      {
        flex_direction: 'row',
        flex_direction_mobile: 'column',
        flex_wrap: 'wrap',
        flex_justify_content: 'space-around',
        flex_gap: { column: '30', row: '30', isLinked: true, unit: 'px' },
      },
      trustItems
    );

    return this.createContainer(
      {
        background_color: '#ffffff',
        border_border: 'solid',
        border_width: { top: '1', right: '0', bottom: '1', left: '0', unit: 'px', isLinked: false },
        border_color: '#e9ecef',
      },
      [innerContainer]
    );
  }

  private createContentSection(section: EnhanceResult['sections'][0]): ElementorContainer {
    const widgets: ElementorWidget[] = [];

    if (section.heading) {
      const headingWidget = getWidget('heading', this.options.usePorto);
      widgets.push(
        this.createWidget(headingWidget, {
          title: section.heading,
          heading_tag: 'h2',
          title_typography_typography: 'custom',
          title_typography_font_size: { size: 36, unit: 'px' },
          title_typography_font_size_mobile: { size: 28, unit: 'px' },
          title_typography_font_weight: '700',
          title_color: '#1a1a1a',
          align: 'left',
        })
      );
    }

    widgets.push(
      this.createWidget('text-editor', {
        editor: section.content,
        typography_typography: 'custom',
        typography_font_size: { size: 17, unit: 'px' },
        typography_font_size_mobile: { size: 16, unit: 'px' },
        typography_line_height: { size: 1.7, unit: 'em' },
        text_color: '#333333',
      })
    );

    if (section.items && section.items.length > 0) {
      widgets.push(
        this.createWidget('icon-list', {
          icon_list: section.items.map((item) => ({
            text: item,
            selected_icon: { value: 'fas fa-check', library: 'fa-solid' },
          })),
          icon_color: '#28a745',
          text_color: '#333333',
          typography_typography: 'custom',
          typography_font_size: { size: 16, unit: 'px' },
          space_between: { size: 15, unit: 'px' },
        })
      );
    }

    return this.createContainer({}, widgets);
  }

  private createProofSection(section: EnhanceResult['sections'][0]): ElementorContainer {
    const testimonialWidget = getWidget('testimonial', this.options.usePorto);
    const headingWidget = getWidget('sectionTitle', this.options.usePorto);

    const widgets: ElementorWidget[] = [
      this.createWidget(headingWidget, {
        title: section.heading || 'Hva kundene sier',
        heading_tag: 'h2',
        title_typography_typography: 'custom',
        title_typography_font_size: { size: 32, unit: 'px' },
        title_typography_font_size_mobile: { size: 26, unit: 'px' },
        title_typography_font_weight: '700',
        title_color: '#1a1a1a',
        align: 'center',
      }),
    ];

    // Create testimonial widgets from items or default content
    const testimonials = section.items || [
      '"Fantastisk service og kvalitet. Anbefales på det sterkeste!" - Kunde',
    ];

    const testimonialContainer = this.createContainer(
      {
        flex_direction: 'row',
        flex_direction_mobile: 'column',
        flex_wrap: 'wrap',
        flex_justify_content: 'center',
        flex_gap: { column: '30', row: '30', isLinked: true, unit: 'px' },
      },
      testimonials.map((testimonial) =>
        this.createWidget(testimonialWidget, {
          testimonial_content: testimonial.replace(/^["']|["']$/g, ''),
          testimonial_name: 'Fornøyd kunde',
          testimonial_job: '',
          alignment: 'center',
          content_content_color: '#333333',
          name_text_color: '#0056b3',
          name_typography_typography: 'custom',
          name_typography_font_weight: '600',
        })
      )
    );

    return this.createContainer(
      {
        background_color: '#f8f9fa',
      },
      [...widgets, testimonialContainer]
    );
  }

  private createCtaSection(
    section: EnhanceResult['sections'][0],
    content: EnhanceResult
  ): ElementorContainer {
    const ctaWidget = getWidget('cta', this.options.usePorto);
    const headingWidget = getWidget('heading', this.options.usePorto);
    const buttonWidget = getWidget('button', this.options.usePorto);

    const widgets: ElementorWidget[] = [
      this.createWidget(headingWidget, {
        title: section.heading || 'Klar til å komme i gang?',
        heading_tag: 'h2',
        title_typography_typography: 'custom',
        title_typography_font_size: { size: 36, unit: 'px' },
        title_typography_font_size_mobile: { size: 28, unit: 'px' },
        title_typography_font_weight: '700',
        title_color: '#ffffff',
        align: 'center',
      }),
    ];

    if (section.subheading || section.content) {
      widgets.push(
        this.createWidget('text-editor', {
          editor: `<p style="text-align: center; color: #ffffff; font-size: 18px;">${section.subheading || section.content}</p>`,
          text_color: '#ffffff',
          align: 'center',
        })
      );
    }

    widgets.push(
      this.createWidget(buttonWidget, {
        text: 'Kontakt oss nå',
        link: { url: '#kontakt', is_external: false },
        btn_type: 'btn-light',
        btn_size: 'btn-lg',
        btn_skin: 'custom',
        btn_color: '#0056b3',
        btn_bg_color: '#ffffff',
        btn_hover_color: '#ffffff',
        btn_hover_bg_color: '#003d80',
        border_radius: { size: 4, unit: 'px' },
        align: 'center',
      })
    );

    return this.createContainer(
      {
        background_background: 'gradient',
        background_color: '#0056b3',
        background_color_b: '#003d80',
        padding: {
          top: '80',
          right: '20',
          bottom: '80',
          left: '20',
          unit: 'px',
          isLinked: false,
        },
        padding_mobile: {
          top: '50',
          right: '15',
          bottom: '50',
          left: '15',
          unit: 'px',
          isLinked: false,
        },
      },
      widgets
    );
  }

  private createFaqSection(section: EnhanceResult['sections'][0]): ElementorContainer {
    const headingWidget = getWidget('heading', this.options.usePorto);

    const widgets: ElementorWidget[] = [
      this.createWidget(headingWidget, {
        title: section.heading || 'Ofte stilte spørsmål',
        heading_tag: 'h2',
        title_typography_typography: 'custom',
        title_typography_font_size: { size: 32, unit: 'px' },
        title_typography_font_size_mobile: { size: 26, unit: 'px' },
        title_typography_font_weight: '700',
        title_color: '#1a1a1a',
        align: 'center',
      }),
    ];

    // FAQ content as HTML
    widgets.push(
      this.createWidget('text-editor', {
        editor: section.content,
        typography_typography: 'custom',
        typography_font_size: { size: 16, unit: 'px' },
        typography_line_height: { size: 1.7, unit: 'em' },
        text_color: '#333333',
      })
    );

    return this.createContainer({}, widgets);
  }

  private createFeaturesSection(section: EnhanceResult['sections'][0]): ElementorContainer {
    const iconBoxWidget = getWidget('iconBox', this.options.usePorto);
    const headingWidget = getWidget('sectionTitle', this.options.usePorto);
    const icons = PORTO_ICON_SETS.features;

    const widgets: ElementorWidget[] = [];

    if (section.heading) {
      widgets.push(
        this.createWidget(headingWidget, {
          title: section.heading,
          heading_tag: 'h2',
          title_typography_typography: 'custom',
          title_typography_font_size: { size: 32, unit: 'px' },
          title_typography_font_size_mobile: { size: 26, unit: 'px' },
          title_typography_font_weight: '700',
          title_color: '#1a1a1a',
          align: 'center',
        })
      );
    }

    const items = section.items || [];
    const featureWidgets = items.map((item, index) =>
      this.createWidget(iconBoxWidget, {
        selected_icon: { value: icons[index % icons.length], library: 'fa-solid' },
        title_text: item,
        description_text: '',
        title_size: 'h4',
        icon_color: '#0056b3',
        title_color: '#1a1a1a',
        position: 'left',
        title_typography_typography: 'custom',
        title_typography_font_size: { size: 18, unit: 'px' },
        title_typography_font_weight: '600',
      })
    );

    const featuresContainer = this.createContainer(
      {
        flex_direction: 'row',
        flex_direction_mobile: 'column',
        flex_wrap: 'wrap',
        flex_justify_content: 'center',
        flex_gap: { column: '30', row: '30', isLinked: true, unit: 'px' },
      },
      featureWidgets
    );

    return this.createContainer({}, [...widgets, featuresContainer]);
  }

  private createGenericSection(section: EnhanceResult['sections'][0]): ElementorContainer {
    const widgets: ElementorWidget[] = [];

    if (section.heading) {
      const headingWidget = getWidget('heading', this.options.usePorto);
      widgets.push(
        this.createWidget(headingWidget, {
          title: section.heading,
          heading_tag: 'h2',
          title_typography_typography: 'custom',
          title_typography_font_size: { size: 32, unit: 'px' },
          title_typography_font_size_mobile: { size: 26, unit: 'px' },
          title_typography_font_weight: '700',
          title_color: '#1a1a1a',
        })
      );
    }

    widgets.push(
      this.createWidget('text-editor', {
        editor: section.content,
        typography_typography: 'custom',
        typography_font_size: { size: 17, unit: 'px' },
        typography_line_height: { size: 1.7, unit: 'em' },
        text_color: '#333333',
      })
    );

    return this.createContainer({}, widgets);
  }

  private createDefaultCtaSection(content: EnhanceResult): ElementorContainer {
    return this.createCtaSection(
      {
        type: 'cta',
        heading: 'Klar til å komme i gang?',
        subheading: `Ta kontakt med oss i dag for å lære mer om ${content.focusKeyword}.`,
        content: '',
      },
      content
    );
  }
}

export function generateElementorTemplate(content: EnhanceResult, options?: Partial<GeneratorOptions>): ElementorElement[] {
  const generator = new ElementorGenerator(options);
  return generator.generate(content);
}
