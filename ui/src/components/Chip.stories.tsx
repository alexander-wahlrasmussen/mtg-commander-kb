import type { Meta, StoryObj } from "@storybook/react";
import { Chip } from "./Chip";

const meta: Meta<typeof Chip> = { title: "Chip", component: Chip };
export default meta;
type Story = StoryObj<typeof Chip>;

export const Off: Story = { args: { label: "Lightning War", color: "#338ced" } };
export const On: Story = { args: { label: "Radiation Sickness", active: true, color: "#00a888" } };

export const Row: Story = {
  render: () => (
    <div style={{ display: "flex", gap: 7, flexWrap: "wrap" }}>
      <Chip label="Genome Project" active color="#338ced" />
      <Chip label="Radiation Sickness" active color="#e76624" />
      <Chip label="Grand Design" color="#00a888" />
      <Chip label="Calamity Tax" color="#d28e05" />
    </div>
  ),
};
