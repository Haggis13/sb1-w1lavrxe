import type { ElementorWidgetType } from '../types';

export interface WidgetMapping {
  portoWidget: ElementorWidgetType;
  elementorFallback: ElementorWidgetType;
  happyAddonsFallback?: ElementorWidgetType;
}

// Porto widget mappings with fallbacks
export const PORTO_WIDGET_MAP: Record<string, WidgetMapping> = {
  heading: {
    portoWidget: 'porto_heading',
    elementorFallback: 'heading',
  },
  ultimateHeading: {
    portoWidget: 'porto_ultimate_heading',
    elementorFallback: 'heading',
  },
  sectionTitle: {
    portoWidget: 'porto_section_title',
    elementorFallback: 'heading',
  },
  button: {
    portoWidget: 'porto_button',
    elementorFallback: 'button',
  },
  iconBox: {
    portoWidget: 'porto_icon_box',
    elementorFallback: 'icon-box',
    happyAddonsFallback: 'ha-icon-box',
  },
  infoBox: {
    portoWidget: 'porto_info_box',
    elementorFallback: 'icon-box',
    happyAddonsFallback: 'ha-card',
  },
  contentBox: {
    portoWidget: 'porto_content_box',
    elementorFallback: 'text-editor',
  },
  testimonial: {
    portoWidget: 'porto_testimonial',
    elementorFallback: 'testimonial',
    happyAddonsFallback: 'ha-testimonial',
  },
  counter: {
    portoWidget: 'porto_stat_counter',
    elementorFallback: 'counter',
  },
  countdown: {
    portoWidget: 'porto_countdown',
    elementorFallback: 'counter',
  },
  blockquote: {
    portoWidget: 'porto_blockquote',
    elementorFallback: 'text-editor',
  },
  cta: {
    portoWidget: 'porto_cta',
    elementorFallback: 'button',
  },
};

export type WidgetMappingKey = keyof typeof PORTO_WIDGET_MAP;

export function getWidget(key: WidgetMappingKey, usePorto = true, useHappyAddons = false): ElementorWidgetType {
  const mapping = PORTO_WIDGET_MAP[key];
  if (!mapping) return 'text-editor';

  if (usePorto) {
    return mapping.portoWidget;
  }

  if (useHappyAddons && mapping.happyAddonsFallback) {
    return mapping.happyAddonsFallback;
  }

  return mapping.elementorFallback;
}

export const PORTO_BUTTON_STYLES = {
  primary: {
    btn_type: 'btn-primary',
    btn_size: 'btn-lg',
    btn_skin: 'custom',
    btn_color: '#ffffff',
    btn_bg_color: '#0056b3',
    btn_hover_color: '#ffffff',
    btn_hover_bg_color: '#003d80',
    border_radius: { size: 4, unit: 'px' },
  },
  secondary: {
    btn_type: 'btn-secondary',
    btn_size: 'btn-lg',
    btn_skin: 'custom',
    btn_color: '#333333',
    btn_bg_color: '#f8f9fa',
    btn_hover_color: '#ffffff',
    btn_hover_bg_color: '#6c757d',
    border_radius: { size: 4, unit: 'px' },
  },
  outline: {
    btn_type: 'btn-outline-primary',
    btn_size: 'btn-lg',
    btn_skin: 'custom',
    btn_color: '#0056b3',
    btn_bg_color: 'transparent',
    btn_hover_color: '#ffffff',
    btn_hover_bg_color: '#0056b3',
    border_radius: { size: 4, unit: 'px' },
  },
};

export const PORTO_ICON_SETS = {
  features: ['fas fa-check-circle', 'fas fa-star', 'fas fa-shield-alt', 'fas fa-award'],
  contact: ['fas fa-phone', 'fas fa-envelope', 'fas fa-map-marker-alt', 'fas fa-clock'],
  business: ['fas fa-handshake', 'fas fa-chart-line', 'fas fa-users', 'fas fa-cogs'],
  trust: ['fas fa-lock', 'fas fa-certificate', 'fas fa-medal', 'fas fa-thumbs-up'],
};
