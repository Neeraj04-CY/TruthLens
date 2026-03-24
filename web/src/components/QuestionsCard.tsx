import { CircleHelp } from "lucide-react";
import { DashboardCard, CardTitle } from "./ui/cards";

type QuestionsCardProps = {
  questions: string[];
};

export default function QuestionsCard({ questions }: QuestionsCardProps) {
  return (
    <DashboardCard>
      <div className="flex items-center gap-2">
        <CircleHelp className="h-4 w-4 text-cyan-300" />
        <CardTitle>Suggested Questions</CardTitle>
      </div>
      {questions.length === 0 ? (
        <p className="mt-3 text-sm text-slate-300">No additional investigation questions generated.</p>
      ) : (
        <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-slate-200">
          {questions.map((question) => (
            <li key={question}>{question}</li>
          ))}
        </ul>
      )}
    </DashboardCard>
  );
}
