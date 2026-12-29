const event = {
  name: 'Strait of Hormuz reopens',
  description:
    'Commercial vessels can transit the strait again. The terms of passage depend on the selected regime.',
}

function regime(name, description, branches) {
  return {
    name,
    description,
    paths: branches.map(([a, b, c, d]) => [
      event,
      { name: a, description: b },
      { name: c, description: d },
    ]),
  }
}

export default {
  event,
  hypothesis: null,
  regimes: [
    regime(
      'Diplomatic resolution',
      'A durable agreement restores unrestricted commercial passage.',
      [
        [
          'Oil exports recover',
          'Tankers can move stored crude out of Gulf terminals, increasing the supply available to refiners.',
          'Crude oil prices fall',
          'More crude reaches buyers and the premium for disruption eases. A demand surge could offset the price effect.',
        ],
        [
          'Shipping risk declines',
          'A lasting agreement reduces the perceived risk of vessel losses, easing pressure on insurance costs.',
          'Tanker rates soften',
          'More ships become willing to transit the route. Additional capacity could push freight rates lower.',
        ],
      ],
    ),
    regime(
      'Military escorts',
      'Commercial ships move in protected convoys while hostilities continue.',
      [
        [
          'Convoys constrain flow',
          'Ships wait for limited escort slots, slowing the recovery in export volumes.',
          'Oil prices hold firm',
          'Limited throughput keeps prompt supply tight despite the reopening.',
        ],
        [
          'Voyage costs stay high',
          'Insurance and crew costs remain elevated in a military corridor.',
          'Freight rates stay elevated',
          'Shipowners seek compensation for delays and danger on each voyage.',
        ],
      ],
    ),
    regime(
      'Fragile ceasefire',
      'A temporary truce allows shipping while negotiations remain unresolved.',
      [
        [
          'Cargoes resume slowly',
          'Some exporters restart shipments while others wait for stronger guarantees.',
          'Oil prices ease modestly',
          'New barrels relieve some supply pressure, but buyers still face the risk of a renewed closure.',
        ],
        [
          'Hedging demand persists',
          'Importers retain protection against disruption because the truce has a short horizon.',
          'Oil volatility stays high',
          'Demand for protection supports option premiums even as physical flows recover.',
        ],
      ],
    ),
  ],
}
