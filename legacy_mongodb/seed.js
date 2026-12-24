const ProjectData = require('./models/ProjectData'); 
const connectDB = require('./config/db'); const seedData = [ { geneSymbol: 'FOXO3', importanceScore: 9.5, 
    targetProtein: 'FOXO3', compounds: [{ name: 'CompoundA', score: 8.9 }] },
     { geneSymbol: 'TP53', importanceScore: 9.8, targetProtein: 'p53', compounds: [{ name: 'CompoundB', score: 9.2 }] } ];
      const runSeed = async () => { await connectDB();
         await ProjectData.deleteMany({}); 
         await ProjectData.insertMany(seedData); 
         console.log('Data seeded successfully');
          process.exit(); };
           runSeed();