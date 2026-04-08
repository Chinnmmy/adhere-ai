import { pgTable, text, integer, timestamp, serial, uuid } from "drizzle-orm/pg-core";
import { createInsertSchema } from "drizzle-zod";
import { z } from "zod/v4";

export const symptomLogsTable = pgTable("symptom_logs", {
  id: serial("id").primaryKey(),
  userId: uuid("user_id").notNull(),
  symptom: text("symptom").notNull(),
  severity: integer("severity"),
  notes: text("notes"),
  type: text("type").notNull().default("symptom"),
  timestamp: timestamp("timestamp").notNull().defaultNow(),
});

export const insertSymptomLogSchema = createInsertSchema(symptomLogsTable).omit({ id: true, timestamp: true });
export type InsertSymptomLog = z.infer<typeof insertSymptomLogSchema>;
export type SymptomLog = typeof symptomLogsTable.$inferSelect;
