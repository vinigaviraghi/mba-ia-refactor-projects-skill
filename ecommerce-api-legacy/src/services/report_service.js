class ReportService {
    constructor(repository) { this.repository = repository; }
    async financialReport() {
        const rows = await this.repository.financialReport();
        const courses = new Map();
        for (const row of rows) {
            if (!courses.has(row.course)) courses.set(row.course, { course: row.course, revenue: 0, students: [] });
            const item = courses.get(row.course);
            if (row.student !== null) item.students.push({ student: row.student, paid: row.paid || 0 });
            item.revenue += Number(row.revenue) || 0;
        }
        return Array.from(courses.values());
    }
}
module.exports = ReportService;
