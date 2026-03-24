export type ConflictGroup = {
  topic: string;
  statements: string[];
  type: string[];
  summary: string;
};

export type ConflictItem = {
  subject: string;
  attribute: string;
  value_1: string;
  value_2: string;
  sentence_1: string;
  sentence_2: string;
  fact_1?: string;
  fact_2?: string;
  conflict_type: string;
  conflict_types: string[];
  time_context: string;
};

export type TimelineVariation = {
  type: string;
  sentence_1: string;
  sentence_2: string;
  time_1: string | null;
  time_2: string | null;
  explanation: string;
};

export type TimelineEvent = {
  subject: string;
  attribute: string;
  value: string;
  time: string;
  action?: string;
  sentence: string;
};

export type StatementScore = {
  sentence: string;
  score: number;
};

export type AnalyzeResponse = {
  error?: boolean;
  verdict: "High Confidence" | "Moderate Confidence" | "Low Confidence" | string;
  presentation_summary: string;
  top_fact: string;
  reliability_score: number;
  decision_trace: {
    selected_statement: string;
    score: number;
    reason: string;
    penalty_summary: string[];
  };
  conflict_summary_table: Array<{
    attribute: string;
    conflicts: number;
  }>;
  grouped_conflicts: Array<{
    attribute: string;
    group: string;
    items: ConflictItem[];
    statements: string[];
    count: number;
  }>;
  timeline_variations: TimelineVariation[];
  scored_facts: StatementScore[];
  metrics: {
    total_statements: number;
    total_attributes_detected: number;
    contradictions: number;
    avg_confidence: number;
    most_conflicted_attribute: string;
    timeline_variations?: number;
    consistency_score?: number;
  };
  suggested_questions: string[];
  timeline?: TimelineEvent[];
  truth_report?: string;
  conflict_types_summary?: Array<{
    type: string;
    count: number;
  }>;
  contradiction_graph?: Array<{
    subject: string;
    attribute: string;
    statements: Array<{
      value: string;
      source: string;
    }>;
    conflicts: boolean;
  }>;
  document_stats?: Array<{
    document: string;
    facts: number;
    contradictions: number;
    reliability: number;
  }>;
  debug_data?: {
    extracted_facts: Array<{
      subject: string;
      attribute: string;
      value: string;
      normalized_value?: string;
      sentence: string;
      source_document?: string;
      negated?: boolean;
    }>;
    normalized_attributes: Array<{
      subject: string;
      attribute: string;
      normalized_value: string;
      sentence: string;
      source_document?: string;
    }>;
    detected_conflicts: ConflictItem[];
  };
};

export type AnalyzeFilesResponse = AnalyzeResponse & {
  most_likely_truth: string;
  timeline: TimelineEvent[];
  truth_report: string;
};

export type DemoScenarios = {
  negation_demo: string;
  location_demo: string;
  heavy_contradiction_demo: string;
  clean_demo: string;
  negation?: string;
  location?: string;
  heavy_contradiction?: string;
  clean?: string;
};

export async function analyzeText(text: string): Promise<AnalyzeResponse> {
  const response = await fetch("http://localhost:8000/analyze", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ text }),
  });

  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`);
  }

  return (await response.json()) as AnalyzeResponse;
}

export async function getDemoScenarios(): Promise<DemoScenarios> {
  const response = await fetch("http://localhost:8000/demo-scenarios");
  if (!response.ok) {
    throw new Error(`Demo scenarios request failed: ${response.status}`);
  }
  return (await response.json()) as DemoScenarios;
}

export async function analyzeFiles(files: File[]): Promise<AnalyzeFilesResponse> {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));

  const response = await fetch("http://localhost:8000/analyze-files", {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`File analysis request failed: ${response.status}`);
  }

  return (await response.json()) as AnalyzeFilesResponse;
}
