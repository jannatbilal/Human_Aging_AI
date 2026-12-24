const mongoose = require('mongoose');
 const projectDataSchema = new mongoose.Schema({ geneSymbol: { type: String, required: true }, 
    importanceScore: Number, targetProtein: String, 
    compounds: [{ name: String, score: Number }] });
     module.exports = mongoose.model('ProjectData', projectDataSchema);