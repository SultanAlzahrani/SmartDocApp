import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
} from "recharts";
import {
  getClassStats,
  getSourceStats,
  getConfidenceStats,
  getTimelineStats,
} from "../services/analyticsService";
import "../styles/dashboard.css";
import NotificationWidget from "../components/NotificationWidget";

const COLORS = [
  "#003366",
  "#0074cc",
  "#00c49f",
  "#ffbb28",
  "#ff5f5f",
  "#8884d8",
];

const DashboardPage = () => {
  const [classData, setClassData] = useState([]);
  const [sourceData, setSourceData] = useState([]);
  const [confidence, setConfidence] = useState({});
  const [timelineData, setTimelineData] = useState([]);

  useEffect(() => {
    getClassStats().then(setClassData);
    getSourceStats().then(setSourceData);
    getConfidenceStats().then(setConfidence);
    getTimelineStats().then(setTimelineData);
  }, []);

  return (
    <div className="dashboard-container">
      <h2>📊 Dashboard Analytics</h2>

      <div className="dashboard-section">
        <h3>Class Distribution</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={classData}>
            <XAxis dataKey="label" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="count" fill="#003366" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="dashboard-section">
        <h3>Source Breakdown</h3>
        <ResponsiveContainer width="100%" height={250}>
          <PieChart>
            <Pie
              data={sourceData}
              dataKey="count"
              nameKey="source"
              outerRadius={100}
              label
            >
              {sourceData.map((_, i) => (
                <Cell key={i} fill={COLORS[i % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
          </PieChart>
        </ResponsiveContainer>
      </div>

      <div className="dashboard-section">
        <h3>Timeline of Classifications</h3>
        <ResponsiveContainer width="100%" height={250}>
          <BarChart data={timelineData}>
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="count" fill="#0074cc" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default DashboardPage;
