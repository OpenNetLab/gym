#pragma once

#include <cstdint>
#include <ostream>

#include "ns3/tag.h"

namespace ns3 {

// Simulator-only metadata carried with the packet, including through queues.
// This tag does not add bytes to the RTP packet on the simulated link.
class SimulationSendTimeTag : public Tag {
public:
  explicit SimulationSendTimeTag(uint64_t nanoseconds = 0)
      : m_nanoseconds(nanoseconds) {}

  static TypeId GetTypeId() {
    static TypeId tid = TypeId("ns3::SimulationSendTimeTag")
        .SetParent<Tag>()
        .AddConstructor<SimulationSendTimeTag>();
    return tid;
  }

  TypeId GetInstanceTypeId() const override { return GetTypeId(); }
  uint32_t GetSerializedSize() const override { return sizeof(m_nanoseconds); }
  void Serialize(TagBuffer buffer) const override { buffer.WriteU64(m_nanoseconds); }
  void Deserialize(TagBuffer buffer) override { m_nanoseconds = buffer.ReadU64(); }
  void Print(std::ostream& os) const override { os << m_nanoseconds << " ns"; }
  uint64_t GetNanoseconds() const { return m_nanoseconds; }

private:
  uint64_t m_nanoseconds;
};

}  // namespace ns3
