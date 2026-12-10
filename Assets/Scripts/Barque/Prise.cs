using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Prise : MonoBehaviour
{
    [SerializeField] private Rigidbody rb;
    public void Decrocher()
    {
        transform.SetParent(null);
        rb.isKinematic=false;

    }
    // Start is called before the first frame update
    void Start()
    {
        rb = GetComponent<Rigidbody>();
        rb.isKinematic=true;
    }

    // Update is called once per frame
    void Update()
    {
        
    }
}
