using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class ObjetBarque : MonoBehaviour
{
    [SerializeField] private bool dansBarque = false;
    [SerializeField] private Rigidbody rb;
    [SerializeField] private Transform Barque;
    public void OnTriggerEnter(Collider other)
    {
        if (other.CompareTag("ZoneBarque"))
        {
            dansBarque=true;
            Barque=other.transform.parent;
        }
    }
    public void OnTriggerExit(Collider other)
    {
        if (other.CompareTag("ZoneBarque"))
        {
            dansBarque = false;
        }
    }
    public void Lacher()
    {
        if (dansBarque)
        {
            transform.SetParent(Barque);
        }
        else
        {
            transform.SetParent(null);
            rb.isKinematic=false;
        }
    }
    // Start is called before the first frame update
    void Start()
    {
        rb=GetComponent<Rigidbody>();
    }

    // Update is called once per frame
    void Update()
    {
        
    }
}
