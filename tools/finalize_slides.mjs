import path from 'node:path';
import {finalizePresentation} from 'file:///C:/Users/darkh/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations/container_tools/artifact_tool_utils.mjs';
const cwd=process.cwd();
const revision=Date.now();
const skill='C:/Users/darkh/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
const result=await finalizePresentation({
 workspaceDir:cwd,candidatePath:path.join(cwd,'.build/slides-draft.pptx'),
 finalPath:path.join(cwd,`deliverables/FitTrack_AI_presentation_${revision}.pptx`),
 pythonExecutable:'C:/Users/darkh/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe',
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],
 explicitTotalSlideCount:9,verifyArtifactToolImport:true,
 receiptPath:path.join(cwd,`.build/slides-validation-${revision}.json`),
});
console.log(JSON.stringify(result));
