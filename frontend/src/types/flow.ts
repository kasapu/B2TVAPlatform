/**
 * TypeScript types for Flow management
 */

export interface FlowNode {
  id: string;
  type: 'start' | 'intent' | 'response' | 'condition' | 'end';
  position: { x: number; y: number };
  data: any;
  next?: string[];
  branches?: Record<string, string>;
}

export interface FlowEdge {
  source: string;
  target: string;
  label?: string;
}

export interface FlowDefinition {
  nodes: FlowNode[];
  edges?: FlowEdge[];
}

export interface Flow {
  id: string;
  name: string;
  description?: string;
  version: string;
  definition: FlowDefinition;
  phone_numbers: string[];
  is_active: boolean;
  is_published: boolean;
  created_at: string;
  updated_at: string;
}

export interface FlowListResponse {
  flows: Flow[];
  total: number;
  page: number;
  limit: number;
}

export interface FlowCreateRequest {
  name: string;
  description?: string;
  version?: string;
  definition?: FlowDefinition;
  phone_numbers?: string[];
}

export interface FlowUpdateRequest {
  name?: string;
  description?: string;
  version?: string;
  definition?: FlowDefinition;
  phone_numbers?: string[];
  is_active?: boolean;
}
