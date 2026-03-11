# Domain Foundation

## 1. Purpose

This document defines the domain foundation that should exist before detailed schemas, workflow logic, or broad implementation are finalized.

It answers five questions:

1. What is the proposed nuclear engineering domain map?
2. What is the object taxonomy for platform scope?
3. What decisions does the platform need to support by object class?
4. What context dimensions matter by decision type?
5. What is the narrowest viable v1 slice?

The purpose of this document is not to model the whole nuclear world in full detail. The purpose is to create the minimum domain structure needed to build the system deliberately.

## 2. Proposed Nuclear Engineering Domain Map

The platform should think about the nuclear engineering world as a layered hierarchy rather than as a flat list of equipment.

### 2.1 Layer 1: Facility Context

This is the top-level operating context.

Examples:

- nuclear power plant
- research reactor
- fuel cycle facility
- waste management facility
- decommissioning site

Why it matters:

- determines regulatory context
- determines lifecycle phase
- constrains applicable standards and asset types

### 2.2 Layer 2: System Context

This is the functional system in which an object exists.

Examples:

- primary coolant system
- auxiliary cooling system
- feedwater system
- chemical and volume control system
- ventilation system
- waste processing system
- instrumentation and control system
- fire protection system

Why it matters:

- defines function and consequence of failure
- determines operating conditions and safety relevance

### 2.3 Layer 3: Subsystem Context

This is the narrower engineering segment or mission-specific grouping.

Examples:

- pump train
- valve manifold
- sampling loop
- heat removal branch
- drain path
- shielding interface

Why it matters:

- adds local function and dependency context
- helps define redundancy, isolation, and maintenance constraints

### 2.4 Layer 4: Object Context

This is the actual physical or logical object being reasoned about.

Examples:

- pump
- valve
- heat exchanger
- tank
- pipe segment
- reducer
- flange
- support
- sensor
- controller
- filter

Why it matters:

- this is where selection and validation decisions are executed

### 2.5 Layer 5: Qualification And Lifecycle Context

This is the context that governs whether the object is acceptable beyond nominal engineering fit.

Examples:

- seismic qualification
- radiation qualification
- environmental qualification
- maintainability and accessibility
- inspection strategy
- replacement strategy
- decommissioning relevance

Why it matters:

- prevents the system from making shallow decisions based only on process parameters

## 3. Object Taxonomy For Platform Scope

The platform should use a controlled taxonomy. This does not mean every object must be deeply modeled at once. It means the platform needs a stable object universe.

### 3.1 Major Object Domains

#### A. Fluid-Moving Equipment

- pumps
- compressors
- blowers
- fans

#### B. Flow Control And Isolation Equipment

- valves
- actuators
- check valves
- relief devices
- control valves

#### C. Pressure Boundary And Process Conduction Components

- piping
- tubing
- fittings
- flanges
- gaskets
- reducers
- elbows
- tees
- nozzles

#### D. Heat Transfer And Thermal Management Equipment

- heat exchangers
- condensers
- coolers
- heaters

#### E. Storage And Containment Equipment

- tanks
- vessels
- sumps
- containment subassemblies

#### F. Filtration And Treatment Equipment

- filters
- strainers
- ion exchangers
- separators

#### G. Instrumentation And Control Objects

- sensors
- transmitters
- switches
- monitors
- controllers
- logic modules

#### H. Electrical Support Equipment

- motors
- switchgear-related units
- cabling interfaces
- power supply units

#### I. Structural And Support Components

- pipe supports
- hangers
- anchor points
- frames
- shielding supports

#### J. Waste, Shielding, And Decommissioning Objects

- waste transfer components
- contamination control assemblies
- shielding units
- handling fixtures
- segmentation support tools

### 3.2 Recommended Scope Levels

The taxonomy should be maintained at three levels:

1. object domain
2. object class
3. object family

Example:

- domain: fluid-moving equipment
- class: pump
- family: centrifugal pump

This gives enough structure for system reasoning without premature over-modeling.

## 4. Decision Matrix By Object Class

The platform should not make every possible decision for every object class in the first versions.

Instead, define which decisions are relevant by object class.

### 4.1 Decision Types

- selection
- validation
- qualification screening
- standards applicability screening
- replacement suitability
- maintainability review support
- decommissioning review support

### 4.2 Matrix

| Object Class | Selection | Validation | Qualification Screening | Standards Screening | Replacement Suitability | Decommissioning Review |
|---|---|---|---|---|---|---|
| Pump | High | High | High | High | Medium | Low initially |
| Valve | High | High | High | High | Medium | Low initially |
| Heat Exchanger | Medium | High | High | High | Medium | Low initially |
| Tank/Vessel | Medium | High | High | High | Medium | Medium later |
| Piping | Low initially | Medium | High | High | Medium | Medium later |
| Fittings/Flanges/Gaskets | Low initially | Medium | Medium | High | Medium | Medium later |
| Filter/Strainer | Medium | High | Medium | Medium | Medium | Low initially |
| Sensor/Transmitter | Low initially | Medium | High | High | Medium | Low initially |
| Structural Support | Low initially | Medium | High | High | Medium | Medium later |
| Waste/Shielding/Decommissioning Objects | No for v1 | No for v1 | Low initially | Medium | Low | High in later phases |

### 4.3 Interpretation

This matrix suggests that pumps and valves are the strongest early candidates because they have:

- clear engineering function
- established families
- measurable inputs
- strong standards relevance
- meaningful selection and validation workflows

## 5. Context Matrix By Decision Type

The system must know what context matters for each kind of decision.

### 5.1 Context Dimensions

- facility type
- system function
- subsystem role
- object category
- object family or candidate
- fluid or medium
- temperature
- pressure
- flow or capacity
- viscosity or physical properties
- duty profile
- safety class
- radiation environment
- seismic/environmental qualification need
- material compatibility
- maintainability or access constraints
- contamination or decommissioning implications
- standards regime

### 5.2 Matrix

| Decision Type | Must Have Context | Important Additional Context | Usually Optional In Early Versions |
|---|---|---|---|
| Selection | object category, system function, fluid, temperature, duty | pressure, flow, viscosity, safety class, material compatibility | decommissioning implications |
| Validation | object category, proposed family, fluid, temperature, duty | pressure, viscosity, safety class, qualification need, material compatibility | lifecycle retirement context |
| Qualification Screening | object family, safety class, radiation, seismic/environmental conditions | duty, maintenance constraints, standards regime | flow details if not relevant |
| Standards Screening | object class, system context, safety class, lifecycle phase | location, environment, qualification context | fine-grained process values |
| Replacement Suitability | installed family, system role, operating conditions, maintainability constraints | qualification equivalence, standards regime, lifecycle history | high-level abstract intent only |
| Decommissioning Review | object class, contamination context, material, radiation history, access constraints | system role, segmentation constraints, waste route | initial process design values |

### 5.3 Core Insight

The right questions depend on the decision type, not only on the object itself.

That means the dialogue engine should not ask one universal set of questions for all engineering tasks.

## 6. Recommendation For The Narrowest Viable V1 Slice

The narrowest viable v1 slice should be:

**Selection and validation of pump families within fluid service systems, using guided questioning and deterministic rules.**

### 6.1 Why Pumps Are The Best First Slice

Pumps are the best v1 choice because they have:

- clear and well-understood family distinctions
- common engineering decision patterns
- measurable operating inputs
- strong relevance to nuclear systems
- clear opportunities for deterministic logic
- strong value even without modeling the full plant

### 6.2 Why Not All Equipment In V1

Trying to cover pumps, valves, piping, fittings, heat exchangers, instrumentation, and decommissioning objects in v1 would create:

- weak rules
- shallow questioning
- confused outputs
- poor trust
- high maintenance cost

The right strategy is to go deep on one narrow slice, not shallow on the entire domain.

### 6.3 Recommended V1 Boundary

For v1, support only:

- object class: `pump`
- decision types: `selection`, `validation`
- primary context: fluid service, viscosity, temperature, duty
- secondary context: pressure, flow, safety class, radiation, material preference where available

Do not support in v1:

- full valve logic
- piping and fittings selection
- instrumentation support
- decommissioning recommendations
- open-ended standards reasoning without deterministic decision support

### 6.4 Suggested V1 Output Promise

The platform should promise only this in v1:

"Given an engineering request related to pump-family selection or pump-family validation, the system will guide the user to complete the minimum required context, execute deterministic logic, attach supporting evidence where available, and store a reviewable audit record."

That promise is narrow enough to implement well and strong enough to demonstrate the platform model.

## 7. What Should Be Discussed Next

After accepting this foundation, the next discussion should be:

1. pump-family taxonomy for v1
2. decision logic boundaries for pump selection vs validation
3. exact context fields required for pump workflows
4. review-required conditions for pump cases
5. what evidence should be attached in v1

## 8. Final Position

The platform does need a domain-first foundation before schema-first implementation.

But the right move is not to design the whole nuclear world in full detail. The right move is:

- define the domain map
- define the object taxonomy
- define decisions by object class
- define context by decision type
- choose one narrow but valuable first slice

That is the correct bridge between strategic ambition and controlled execution.