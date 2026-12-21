import { loc, type Localized } from '../i18n/language'

export type Slide = {
  id: number
  eyebrow: Localized
  title: Localized
  body: Localized<string[]>
  insight: Localized
  formula?: string
}

export const slides: Slide[] = [
  {
    id: 1,
    eyebrow: loc('Главная идея', 'The core idea'),
    title: loc('Что связывает части целого?', 'What connects the parts of a whole?'),
    body: {
      ru: [
        'Представь, что у тебя есть только частицы и связи между ними. Можно ли по этим связям восстановить пространство и время?',
        'Теория Единого Целого (UWT) предлагает такую гипотезу. В атласе ты можешь исследовать её на простых моделях.',
      ],
      en: [
        'Imagine all you have are particles and the links between them. Can you reconstruct space and time from those links?',
        'Unified Whole Theory (UWT) proposes that you can. The atlas lets you explore this hypothesis through simple models.',
      ],
    },
    insight: loc(
      'Начни с одной частицы и посмотри, что изменится, когда появится вторая.',
      'Start with one particle. What changes when you add a second?',
    ),
    formula: 'U → A → Disc → R → S → Space → Time',
  },
  {
    id: 2,
    eyebrow: loc('Одна часть', 'One part'),
    title: loc('Где находится одна точка?', 'Where is a single point?'),
    body: {
      ru: [
        'Открой «Отношения» и оставь одну часть. Она окажется в начале координат.',
        'Теперь попробуй сказать, как далеко она сдвинулась относительно соседей.',
      ],
      en: [
        'Open Relations and leave just one part. It sits at the origin.',
        'How far has it moved relative to its neighbours?',
      ],
    },
    insight: loc(
      'У одной части нет соседей. В этой модели пока нечего сравнивать.',
      'With just one part, the model has no pair to compare.',
    ),
    formula: 'n = 1 ⇒ n(n−1)/2 = 0',
  },
  {
    id: 3,
    eyebrow: loc('Две части', 'Two parts'),
    title: loc('Первая связь', 'The first link'),
    body: {
      ru: [
        'Добавь вторую часть. Теперь ты можешь отличить A₁ от A₂. В UWT эту возможность обозначают Disc.',
        'Отношение R описывает связь между ними. Можно, например, отслеживать, как меняется расстояние.',
      ],
      en: [
        'Add a second part. You can now tell A₁ and A₂ apart. UWT calls this distinction Disc.',
        'The relation R describes a link between them. For example, you can track how their distance changes.',
      ],
    },
    insight: loc(
      'Сколько пар получится, если добавить третью часть?',
      'How many pairs can you form with a third part?',
    ),
    formula: 'A₁ ≠ A₂ ⇒ Disc(A₁,A₂) ⇒ R(A₁,A₂)',
  },
  {
    id: 4,
    eyebrow: loc('Состояние', 'State'),
    title: loc('Как описать состояние системы', 'How to describe a system'),
    body: {
      ru: [
        'У трёх частей три пары. Запиши расстояние в каждой паре. Получится описание состояния S.',
        'Сдвинь одну часть. Сравни новые расстояния с прежними.',
      ],
      en: [
        'Three parts form three pairs. Record the distance within each pair to describe a state S.',
        'Move one part. Compare the new distances with the previous ones.',
      ],
    },
    insight: loc(
      'В этой модели изменение расстояний даёт меру прошедшего времени.',
      'In this model, changes in distance give a measure of elapsed time.',
    ),
    formula: 'Disc → R → S → Time → d, v, m, p, F, E, L, H',
  },
  {
    id: 5,
    eyebrow: loc('Единое Целое', 'The Unified Whole'),
    title: loc('Кто наблюдает за системой?', 'Who observes the system?'),
    body: {
      ru: [
        'Буквой U в теории обозначают всё, что существует. Наблюдатель и его приборы тоже входят в это целое.',
        'Если ты измеряешь расстояние между двумя частицами, твоя линейка тоже часть мира.',
      ],
      en: [
        'In UWT, U stands for everything that exists. That includes the observer and any measuring instruments.',
        'If you measure the distance between two particles, your ruler is part of the same world.',
      ],
    },
    insight: loc(
      'Как описать целое изнутри?',
      'How can we describe a whole from within?',
    ),
    formula: '∀X: X ⊆ U',
  },
  {
    id: 6,
    eyebrow: loc('Пространство', 'Space'),
    title: loc('Можно ли восстановить форму по расстояниям?', 'Can distances reveal a shape?'),
    body: {
      ru: [
        'Представь три города. Ты знаешь расстояния по прямой между ними, но у тебя нет карты.',
        'По этим трём длинам можно построить треугольник. В UWT исследуют, когда сеть отношений допускает такое геометрическое описание.',
      ],
      en: [
        'Imagine three towns. You know the straight-line distances between them, but have no map.',
        'These three lengths let you draw a triangle. UWT asks when a network of relations admits a geometric description.',
      ],
    },
    insight: loc(
      'Какие свойства фигуры сохранятся, если повернуть карту?',
      'What stays the same when you rotate the map?',
    ),
    formula: 'Space ⊂ Struct(R)',
  },
  {
    id: 7,
    eyebrow: loc('Время', 'Time'),
    title: loc('Как модель измеряет время?', 'How does the model measure time?'),
    body: {
      ru: [
        'В «Отношениях» сравни два состояния S₁ и S₂. Модель суммирует изменения расстояний между частями.',
        'Если все расстояния сохранились, внутреннее время за этот шаг равно нулю.',
      ],
      en: [
        'In Relations, compare states S₁ and S₂. The model adds up the changes in distance between parts.',
        'If every distance stays the same, the internal time for that step is zero.',
      ],
    },
    insight: loc(
      'Значение ΔS на экране показывает, насколько изменилась система.',
      'The value ΔS on screen tells you how much the system changed.',
    ),
    formula: 'Time = T(S₁, S₂)',
  },
  {
    id: 8,
    eyebrow: loc('Центр', 'The centre'),
    title: loc('Откуда вести отсчёт?', 'Where does measurement start?'),
    body: {
      ru: [
        'Выбери одну часть за начало координат. Модель покажет положение остальных относительно неё.',
        'Теперь выбери другую часть. Сравни эту смену точки отсчёта со сдвигом частицы по оси X.',
      ],
      en: [
        'Choose a part as the origin. The model shows where the other parts are relative to it.',
        'Now choose another part. Compare changing the origin with moving a particle along the X axis.',
      ],
    },
    insight: loc(
      'В каком случае изменились расстояния между частями?',
      'Which action changed the distances between parts?',
    ),
    formula: 'Aᵢ ↦ (0, 0, 0)',
  },
  {
    id: 9,
    eyebrow: loc('Монография', 'The monograph'),
    title: loc('Как проверить рассуждение', 'How to check an argument'),
    body: {
      ru: [
        'В монографии UWT собраны определения, исходные допущения и математические выводы.',
        'Возьми одно утверждение и проследи, какие допущения нужны для его вывода.',
      ],
      en: [
        'The UWT monograph sets out definitions, assumptions and mathematical arguments.',
        'Pick one claim and trace the assumptions behind it.',
      ],
    },
    insight: loc(
      'Чтобы судить о природе, выводы модели ещё нужно сопоставить с наблюдениями.',
      'Testing the model against nature also requires observations.',
    ),
    formula: 'A ⇒ B',
  },
  {
    id: 10,
    eyebrow: loc('Открытые задачи', 'Open problems'),
    title: loc('От расстояния к движению', 'From distance to motion'),
    body: {
      ru: [
        'Когда расстояние между двумя частями меняется, можно вычислить скорость их сближения.',
        'В UWT исследуют, можно ли через историю связей также описать массу, силу и энергию.',
      ],
      en: [
        'When the distance between two parts changes, you can calculate how quickly they approach each other.',
        'UWT asks whether a history of connections can also describe mass, force and energy.',
      ],
    },
    insight: loc(
      'Какие измерения позволят проверить эти определения?',
      'Which measurements would let us test these definitions?',
    ),
    formula: 'R, S, Time ⇒ d, v, m, p, F, E, L, H',
  },
  {
    id: 11,
    eyebrow: loc('Модель', 'The model'),
    title: loc('Маленькая вселенная в коде', 'A small universe in code'),
    body: {
      ru: [
        'Пакет uwt_modeling размещает части на дискретной решётке. На каждом шаге программа заново вычисляет связи между ними.',
        'Для суммирования в проекте используют методы Balansis, которые учитывают потери при округлении.',
      ],
      en: [
        'The uwt_modeling package places parts on a discrete grid. At every step the program updates the relations between them.',
        'The project uses Balansis summation methods to account for rounding errors.',
      ],
    },
    insight: loc(
      'В «Отношениях» найди поправку ACT. Как она меняется с числом частей?',
      'Look for the ACT correction in Relations. How does it change as you add parts?',
    ),
    formula: 'ΔR ⇒ Motion ⇒ m, p, F, E',
  },
  {
    id: 12,
    eyebrow: loc('Проверки', 'Model checks'),
    title: loc('Какие проверки проходит модель?', 'What can we test in the model?'),
    body: {
      ru: [
        'Для расстояний можно проверить симметрию и неравенство треугольника. Для скорости можно задать предел и искать его превышения.',
        'Проверки такой проверки относится к конкретному расчёту и его исходным условиям.',
      ],
      en: [
        'For distances, check symmetry and the triangle inequality. For speed, set a limit and look for violations.',
        'Each result applies to a particular calculation and its starting conditions.',
      ],
    },
    insight: loc(
      'Повтори опыт с другими условиями. Сохранился ли результат?',
      'Repeat the experiment with different starting conditions. Does the result hold?',
    ),
    formula: 'd(A,C) ≤ d(A,B) + d(B,C)',
  },
  {
    id: 13,
    eyebrow: loc('Сети', 'Networks'),
    title: loc('Что меняется при закрытии дороги?', 'What changes when a road closes?'),
    body: {
      ru: [
        'Представь сеть городов. Длина пути между ними зависит от доступных дорог.',
        'Закрой один мост. Координаты городов остались прежними, а кратчайший путь мог стать длиннее.',
      ],
      en: [
        'Imagine a network of towns. The travel distance between them depends on the roads available.',
        'Close one bridge. The towns stay in place, yet the shortest route may grow longer.',
      ],
    },
    insight: loc(
      'Для такой задачи важно различать расстояние по прямой и длину маршрута.',
      'Straight-line distance and route length answer different questions.',
    ),
    formula: 'G = ({Aᵢ}, {R(Aᵢ,Aⱼ)})',
  },
  {
    id: 14,
    eyebrow: loc('Устойчивость', 'Stability'),
    title: loc('Как измерить устойчивость?', 'How can we measure stability?'),
    body: {
      ru: [
        'Проследи за одной частицей несколько шагов. Насколько изменились её связи с соседями?',
        'В одной из моделей UWT более устойчивым связям соответствует бо́льшая условная масса.',
      ],
      en: [
        'Follow a particle for several steps. How much have its links to nearby particles changed?',
        'In one UWT model, more stable links correspond to a higher model mass.',
      ],
    },
    insight: loc(
      'Связь этой величины с физической массой остаётся открытым вопросом.',
      'How this quantity relates to physical mass remains an open question.',
    ),
    formula: 'm(Aᵢ) = M(Stab(Aᵢ))',
  },
  {
    id: 15,
    eyebrow: loc('Прогноз', 'Forecasting'),
    title: loc('Как проверить прогноз?', 'How do we test a forecast?'),
    body: {
      ru: [
        'Допустим, у тебя есть десять измерений расстояния. Спрячь последнее и попробуй предсказать его по первым девяти.',
        'Сравни прогноз с десятым измерением. Что получится, если просто повторить девятое значение?',
      ],
      en: [
        'Suppose you have ten distance measurements. Set the last one aside and predict it from the first nine.',
        'Compare your forecast with the tenth measurement. How well would repeating the ninth value work?',
      ],
    },
    insight: loc(
      'Оцени ошибку обоих способов на нескольких последовательностях.',
      'Compare both methods across several sequences.',
    ),
    formula: 'history(S₁, …, Sₙ) → forecast(Sₙ₊₁)',
  },
  {
    id: 16,
    eyebrow: loc('Мысленный опыт', 'Thought experiment'),
    title: loc('Опыт с двумя кубиками', 'An experiment with two blocks'),
    body: {
      ru: [
        'Положи рядом два кубика. Подвинь их вместе на ширину ладони.',
        'Теперь подвинь только один кубик. Сравни расстояние между кубиками в обоих случаях.',
      ],
      en: [
        'Place two blocks side by side. Slide them together by the width of your hand.',
        'Now slide just one block. Compare the distance between the blocks in both cases.',
      ],
    },
    insight: loc(
      'Что заметил бы наблюдатель, который может измерять только это расстояние?',
      'What would an observer notice if they could only measure that distance?',
    ),
    formula: 'd(A + x, B + x) = d(A, B)',
  },
  {
    id: 17,
    eyebrow: loc('Финал', 'Finale'),
    title: loc('От частей к целому', 'From parts to the whole'),
    body: {
      ru: [
        'В UWT всё начинается с вопроса о том, как части единого целого связаны друг с другом.',
        'В атласе ты можешь менять эти связи, наблюдать за системой и искать границы каждой модели.',
      ],
      en: [
        'UWT starts by asking how parts of a whole relate to one another.',
        'In the atlas you can change those links, observe the system and explore the limits of each model.',
      ],
    },
    insight: loc(
      'Открой «Симуляции». Какой результат заставил бы тебя пересмотреть гипотезу?',
      'Open Simulations. What result would make you reconsider the hypothesis?',
    ),
    formula: 'U → Aᵢ → R(Aᵢ, Aⱼ) → S',
  },
]
