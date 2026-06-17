export type NavigationTarget = {
  type: "internal_route" | "mailto" | "external_url";
  value: string;
};

export type NavigationItem = {
  id: string;
  label: string;
  displayOrder: number;
  isActive?: boolean;
  target: NavigationTarget;
};

export type MediaAsset = {
  id: string;
  url: string;
  altText?: string | null;
  width?: number | null;
  height?: number | null;
  aspectRatio?: string | null;
  mimeType?: string | null;
};

export type CallToAction = {
  id: string;
  label: string;
  target: NavigationTarget;
};

export type ContentSectionMedia = {
  media: MediaAsset;
  mediaRole: string;
  displayOrder: number;
};

export type ContentSection = {
  id: string;
  sectionKey: string;
  displayOrder: number;
  eyebrow?: string | null;
  headline?: string | null;
  body?: string | null;
  media?: ContentSectionMedia[];
  callToActions?: CallToAction[];
};

export type Promotion = {
  id: string;
  badgeLabel: string;
  offerText: string;
  qualifierLabel?: string | null;
  discountPercent?: number | null;
  placement: string;
  isActive: boolean;
};

export type ServicePresentation = {
  pageKey: string;
  description: string;
  displayOrder?: number | null;
  image?: MediaAsset;
};

export type ServiceWithPresentation = {
  id: string;
  title: string;
  presentation: ServicePresentation;
};

export type PageSummary = {
  id: string;
  pageKey: string;
  route: string;
  title: string;
  purpose?: string | null;
};

export type HomePagePayload = {
  page: PageSummary;
  sections: ContentSection[];
  promotion: Promotion | null;
  services: ServiceWithPresentation[];
};

export type Footer = {
  monogram: string;
  location: { city: string; state: string; displayLabel: string };
  contactLink: NavigationTarget;
  backgroundImage: MediaAsset;
};

export type SiteLayout = {
  business: {
    tradeName: string;
    monogram: string;
  };
  navigation: NavigationItem[];
  footer: Footer;
  logo?: {
    tradeName?: string;
    homeRoute?: string;
  };
};
