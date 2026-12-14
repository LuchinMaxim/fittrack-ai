import fs from 'node:fs/promises';
import {FileBlob,PresentationFile} from 'file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const p=await PresentationFile.importPptx(await FileBlob.load('../Шаблон презентации.pptx'));
const cloud=JSON.parse(await fs.readFile('docs/cloud_verification.json','utf8'));
if(!cloud.examples.every(x=>x.response.source==='huggingface'))throw Error('Verified cloud ML evidence is required');
const texts=[
 ['FitTrack AI\nУчет тренировок и анализ заметок','Проект по программной инженерии\nПредварительно обученная модель и облачное приложение\n\nАвтор: Лучин Максим Денисович\nГруппа: ИИНм-1-26\nРуководитель: Хамитов Ренат Минзашарифович'],
 ['ОПИСАНИЕ ЗАДАЧИ','Проблема\nТренировочные записи разрознены.\nТрудно сравнивать нагрузку и самочувствие.\n\nПользователь\nЧеловек, который ведёт дневник упражнений.','Цель\nСоздать Web-приложение и API для учета тренировок и анализа текста.\n\nРезультат\nИстория, графики и CSV.\nГотовая модель тональности.\nТесты и GitHub Actions.\nStreamlit и Render.'],
 ['ПРЕДВАРИТЕЛЬНО ОБУЧЕННАЯ МОДЕЛЬ','cointegrated/rubert-tiny-sentiment-balanced\nБиблиотека Hugging Face Transformers\n\nВход: короткая заметка на русском языке.\nВыход: negative, neutral или positive и score.\nДанные: сбалансированные источники из коллекции Сметанина.\nСобственное обучение не выполняется.\n\nМодель анализирует тональность, не здоровье.'],
 ['АРХИТЕКТУРА ПРИЛОЖЕНИЯ','Web: браузер, Streamlit, сервисы Python, SQLite сессии.\nAPI: HTTP-клиент, FastAPI, сервисы Python, отдельная SQLite.\n\nОбщие модули\nВалидация Pydantic, репозиторий, аналитика, ML-адаптер.\n\nХранилища Web и API не синхронизированы.\nРезервный режим явно помечается source=fallback.'],
 ['ДЕМОНСТРАЦИЯ ПРИЛОЖЕНИЯ','Приседания: 3 подхода по 8 повторений с 60 кг.\nСиловой объём: 1440 кг. Оценка 1ПМ: 76 кг.\n\nФактические ответы Render API\n'+cloud.examples.map(x=>`${x.response.label}: score ${x.response.score.toFixed(4)}, запрос ${x.elapsed_seconds.toFixed(3)} с`).join('\n')+'\n\nВо всех трёх ответах source=huggingface.\nМодель готова: ready=true, phase=ready.\nТри примера подтверждают запуск, а не общую точность.'],
 ['ОРГАНИЗАЦИЯ РАЗРАБОТКИ','GitHub\ngithub.com/LuchinMaxim/fittrack-ai\n\nИсходный код, тесты, документация,\nColab-ноутбук, конфигурация Render.\nИстория изменений в Git.','Организация работы\nАвтор: Лучин Максим Денисович.\nМодули разделены по назначению.\nИзменения фиксируются в Git.\nТесты выполняются автоматически.\nИнструкции и результаты опубликованы.'],
 ['ТЕСТИРОВАНИЕ И РАЗВЕРТЫВАНИЕ','22 теста: SQLite, API, аналитика, валидация и Streamlit AppTest.\nGitHub Actions также проверяет настоящий CPU-инференс.\n\nWeb опубликован в Streamlit Community Cloud, API — в Render.\nPyTorch 2.6.0+cpu устанавливается отдельным сценарием сборки.\nОблачная модель проверена: source=huggingface.\n\nВ render.yaml задан autoDeployTrigger: checksPass.\nDeploy b79ebbb завершился успешно с триггером Auto-Deploy.'],
 ['РЕЗУЛЬТАТЫ И ОГРАНИЧЕНИЯ','Подтверждено\nУчет и анализ записей упражнений.\nПрогресс, самочувствие и CSV.\nНастоящий ML в облачном API.\n22 теста и CPU-инференс в CI.\n\nColab-ноутбук подготовлен.','Ограничения\nWeb и API имеют разные базы.\nДневник Web хранится в сессии.\nТональность не оценивает здоровье.\n\nРазвитие продукта\nАккаунты, постоянная БД\nи единый API для интерфейса.'],
 ['СПАСИБО ЗА ВНИМАНИЕ','GitHub: github.com/LuchinMaxim/fittrack-ai\nWeb: fittrack-ai-6c7ekxfbwetyiarrkanclg.streamlit.app\nAPI: fittrack-ai-api.onrender.com/docs'],
];
for(let i=0;i<p.slides.items.length;i++){
 const s=p.slides.items[i];
 s.speakerNotes.text='Источники: https://github.com/LuchinMaxim/fittrack-ai ; https://huggingface.co/cointegrated/rubert-tiny-sentiment-balanced ; https://render.com/docs/blueprint-spec . Реальные облачные ответы: docs/cloud_verification.json. Локальные примеры: docs/model_examples_results.csv. Локальное выполнение ноутбука не означает выполнение в личном аккаунте Google Colab.';
 const shapes=s.shapes.items.filter(x=>String(x.text||'').trim());
 for(let j=0;j<shapes.length;j++){
  const sh=shapes[j]; sh.text=texts[i][j]||'';
  if(i===0){
    sh.text.style={fontFamily:'Arial',fontSize:j===0?'32pt':'18pt',color:'#FFFFFF',bold:j===0};
    if(j===0)sh.position={left:68,top:205,width:1130,height:200};
  }else if(j===0){
    sh.text.style={fontFamily:'Verdana',fontSize:'24pt',color:'#C00000',bold:true,alignment:i===8?'center':'left'};
  }else{
    sh.text.style={fontFamily:'Calibri',fontSize:'20pt',color:'#000000',bold:false,alignment:'left'};
    if(i===1 || i===5 || i===7)sh.position={left:j===1?50:660,top:135,width:560,height:520};
    else sh.position={left:65,top:i===8?495:145,width:1150,height:i===8?140:500};
  }
 }
}
console.log('texts filled');
await (await PresentationFile.exportPptx(p)).save('.build/slides-draft.pptx');
console.log('pptx exported');
