import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import CommunityEventsCalendar from '../CommunityEventsCalendar.vue'

const inDays = (days) => {
  const date = new Date()
  date.setDate(date.getDate() + days)
  date.setHours(10, 0, 0, 0)
  return date.toISOString()
}

describe('CommunityEventsCalendar', () => {
  it('renders live community events and the feed status', () => {
    const start = inDays(7)
    const wrapper = mount(CommunityEventsCalendar, {
      props: {
        communityEvents: [
          {
            id: 'live-1',
            title: 'CyberRunners London',
            start,
            end: start,
            location: 'Harris Park, London',
            description: 'Weekly run and security chat.',
            url: 'https://www.swocts.com/calendar',
            source: 'SWOCTS Hub',
            free: true,
          },
        ],
        sources: [],
        status: 'Live from the SWOCTS Hub calendar.',
      },
      global: {
        stubs: { RouterLink: { template: '<a><slot /></a>' } },
      },
    })

    expect(wrapper.text()).toContain('CyberRunners London')
    expect(wrapper.text()).toContain('Live from the SWOCTS Hub calendar.')
    expect(wrapper.text()).toContain('SWOCTS Hub')
  })

  it('shows the destination host and never renders an unsafe link', () => {
    const start = inDays(7)
    const wrapper = mount(CommunityEventsCalendar, {
      props: {
        communityEvents: [
          {
            id: 'safe-1',
            title: 'Cyber Hive YXU',
            start,
            end: start,
            location: 'London, ON',
            description: 'Monthly meetup.',
            url: 'https://www.eventbrite.ca/e/cyber-hive-tickets-1',
            source: 'Cyber Hive YXU',
          },
          {
            id: 'unsafe-1',
            title: 'Unsafe link',
            start,
            end: start,
            location: 'London, ON',
            description: 'This link must not become an anchor.',
            url: 'javascript:alert(1)',
            source: 'Community',
          },
        ],
        sources: [
          {
            key: 'cyber-hive',
            name: 'Cyber Hive YXU',
            description: 'London meetups',
            location: 'London, ON',
            url: 'https://www.eventbrite.ca/o/cyber-hive-yxu-113603781581',
          },
        ],
      },
      global: {
        stubs: { RouterLink: { template: '<a><slot /></a>' } },
      },
    })

    expect(wrapper.text()).toContain('eventbrite.ca')
    expect(wrapper.find('a[href="javascript:alert(1)"]').exists()).toBe(false)
    expect(wrapper.text()).toContain('External link unavailable')
  })

  it('highlights the next upcoming event', () => {
    const soon = inDays(2)
    const later = inDays(9)
    const wrapper = mount(CommunityEventsCalendar, {
      props: {
        communityEvents: [
          {
            id: 'later',
            title: 'Later meetup',
            start: later,
            end: later,
            location: 'London, ON',
            description: 'Second event.',
            url: 'https://www.swocts.com/calendar',
            source: 'SWOCTS Hub',
          },
          {
            id: 'soon',
            title: 'Sooner meetup',
            start: soon,
            end: soon,
            location: 'London, ON',
            description: 'First event.',
            url: 'https://www.swocts.com/calendar',
            source: 'SWOCTS Hub',
          },
        ],
        sources: [],
      },
      global: {
        stubs: { RouterLink: { template: '<a><slot /></a>' } },
      },
    })

    const featured = wrapper.findAll('.community-event--next')
    expect(featured).toHaveLength(1)
    expect(featured[0].text()).toContain('Sooner meetup')
    expect(featured[0].text()).toContain('Next up')
    expect(wrapper.findAll('.community-event--next')[0].text()).not.toContain('Later meetup')
  })

  it('archives past events at the bottom', () => {
    const upcoming = inDays(5)
    const past = inDays(-20)
    const wrapper = mount(CommunityEventsCalendar, {
      props: {
        communityEvents: [
          {
            id: 'upcoming',
            title: 'Upcoming meetup',
            start: upcoming,
            end: upcoming,
            location: 'London, ON',
            description: 'Still ahead.',
            url: 'https://www.swocts.com/calendar',
            source: 'SWOCTS Hub',
          },
          {
            id: 'past',
            title: 'Past meetup',
            start: past,
            end: past,
            location: 'London, ON',
            description: 'Already happened.',
            url: 'https://www.swocts.com/calendar',
            source: 'SWOCTS Hub',
          },
        ],
        sources: [],
      },
      global: {
        stubs: { RouterLink: { template: '<a><slot /></a>' } },
      },
    })

    const archive = wrapper.find('details.community-events__archive')
    expect(archive.exists()).toBe(true)
    expect(archive.find('summary').text()).toContain('Past events (1)')
    expect(archive.text()).toContain('Past meetup')

    // Check the event list, not the calendar grid: leading-month cells can
    // contain the past event title earlier in the markup depending on the date.
    const html = wrapper.find('.community-events__list').html()
    expect(html.indexOf('Upcoming meetup')).toBeLessThan(html.indexOf('Past meetup'))
    expect(wrapper.find('.community-events__archive .community-event--past').exists()).toBe(true)
  })
})
